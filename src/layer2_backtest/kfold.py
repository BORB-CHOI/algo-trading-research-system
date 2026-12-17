"""연도 단위 K겹 검증 및 다중검정 보정 지표 (ADR-0029, BORB-109).

날짜를 무작위 셔플하지 않고 연도(또는 연속 연도 묶음) 단위로 겹(fold)을 나눈다.
겹 경계에서는 미래 정보 누수를 막기 위해 purge(검증 구간과 보유 기간이 겹치는 거래 제외)와
embargo(검증 구간 직후 N일 이내 진입 거래 제외)를 적용한다.

임계값(겹 수 K, 제외 일수, 합격 기준)은 코드에 못 박지 않고 호출자가 넘긴다(ADR-0009, ADR-0029).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Sequence

import pandas as pd

from src.layer2_backtest.backtest import MIN_RELIABLE_TRADES, Trade


@dataclass(frozen=True)
class _TradeSpan:
    code: str
    entry_date: pd.Timestamp
    exit_date: pd.Timestamp
    net_return: float


@dataclass(frozen=True)
class YearlyFoldSummary:
    fold_index: int
    test_years: tuple[int, ...]
    train_trades: int
    test_trades: int
    purged_trades: int
    embargoed_trades: int
    reliable: bool
    win_rate: float | None
    avg_net_return: float | None
    cum_net_return: float | None


def _normalize_trades(trades: Sequence[Trade | dict[str, Any]]) -> list[_TradeSpan]:
    spans: list[_TradeSpan] = []
    for t in trades:
        if isinstance(t, Trade):
            spans.append(
                _TradeSpan(
                    code=t.code,
                    entry_date=pd.Timestamp(t.entry_date),
                    exit_date=pd.Timestamp(t.exit_date),
                    net_return=float(t.net_return),
                )
            )
        else:
            entry = t.get("entry_date") or t.get("first_fill")
            exit_ = t.get("exit_date") or t.get("last_exit") or entry
            if entry is None or t.get("net_return") is None:
                continue
            spans.append(
                _TradeSpan(
                    code=str(t.get("code", "")),
                    entry_date=pd.Timestamp(entry),
                    exit_date=pd.Timestamp(exit_),
                    net_return=float(t["net_return"]),
                )
            )
    spans.sort(key=lambda s: (s.entry_date, s.exit_date, s.code))
    return spans


def _summarize_returns(rets: list[float]) -> tuple[float | None, float | None, float | None]:
    if not rets:
        return None, None, None
    s = pd.Series(rets, dtype=float)
    win_rate = float((s > 0).mean())
    avg_ret = float(s.mean())
    cum_ret = float((1.0 + s).prod() - 1.0)
    return win_rate, avg_ret, cum_ret


def split_yearly_folds(
    trades: Sequence[Trade | dict[str, Any]],
    *,
    k: int | None = None,
    purge: bool = True,
    embargo_days: int = 0,
) -> list[YearlyFoldSummary]:
    """거래 목록을 연도 단위 K겹으로 나누고 겹별 성적을 계산한다.

    Args:
        trades: Trade 객체 또는 dict(entry_date/first_fill, exit_date/last_exit, net_return) 목록.
        k: 겹 수. None이면 거래가 존재하는 연도 수(연도별 1겹)로 나눈다.
        purge: True이면 검증 겹의 기간과 보유 기간이 겹치는 학습 거래를 제외한다.
        embargo_days: 검증 겹 종료 직후 이 달력일 이내에 진입한 학습 거래를 제외한다.
    """
    if embargo_days < 0:
        raise ValueError("embargo_days 는 0 이상이어야 합니다.")

    spans = _normalize_trades(trades)
    if not spans:
        return []

    years = sorted({s.entry_date.year for s in spans})
    n_folds = len(years) if k is None else int(k)
    if n_folds < 1:
        raise ValueError("겹 수(k)는 1 이상이어야 합니다.")
    n_folds = min(n_folds, len(years))

    # 연도를 순서대로 n_folds 묶음으로 균등 분할 (무작위 셔플 금지)
    fold_year_groups: list[tuple[int, ...]] = []
    base, rem = divmod(len(years), n_folds)
    idx = 0
    for i in range(n_folds):
        size = base + (1 if i < rem else 0)
        fold_year_groups.append(tuple(years[idx : idx + size]))
        idx += size

    results: list[YearlyFoldSummary] = []
    for fold_idx, test_years in enumerate(fold_year_groups):
        test_year_set = set(test_years)
        test_start = pd.Timestamp(year=min(test_years), month=1, day=1)
        test_end = pd.Timestamp(year=max(test_years), month=12, day=31)
        embargo_end = test_end + pd.Timedelta(days=embargo_days)

        test_rets: list[float] = []
        train_count = 0
        purged_count = 0
        embargoed_count = 0

        for s in spans:
            if s.entry_date.year in test_year_set:
                test_rets.append(s.net_return)
                continue

            # purge: 학습 거래의 보유 기간이 검증 구간과 겹치면 제외
            if purge and s.entry_date <= test_end and s.exit_date >= test_start:
                purged_count += 1
                continue

            # embargo: 검증 구간 직후 embargo_days 이내 진입 거래 제외
            if embargo_days > 0 and test_end < s.entry_date <= embargo_end:
                embargoed_count += 1
                continue

            train_count += 1

        win_rate, avg_ret, cum_ret = _summarize_returns(test_rets)
        results.append(
            YearlyFoldSummary(
                fold_index=fold_idx,
                test_years=test_years,
                train_trades=train_count,
                test_trades=len(test_rets),
                purged_trades=purged_count,
                embargoed_trades=embargoed_count,
                reliable=len(test_rets) >= MIN_RELIABLE_TRADES,
                win_rate=win_rate,
                avg_net_return=avg_ret,
                cum_net_return=cum_ret,
            )
        )

    return results


def deflated_sharpe_ratio(returns: Sequence[float], *, n_trials: int = 1) -> float | None:
    """시험 횟수(n_trials)를 반영한 보정 샤프 확률(DSR 근사, 0~1).

    시도 횟수가 늘어날수록 우연히 높은 샤프가 나올 기대 최대치를 빼서 보정한다.
    표본이 2건 미만이거나 표준편차가 0이면 None을 돌려준다.
    """
    if n_trials < 1:
        raise ValueError("n_trials 는 1 이상이어야 합니다.")
    if len(returns) < 2:
        return None

    s = pd.Series(returns, dtype=float)
    std = float(s.std(ddof=1))
    if std <= 0.0 or math.isnan(std):
        return None

    n = len(s)
    sr = float(s.mean()) / std
    skew = float(s.skew()) if n >= 3 else 0.0
    kurt = float(s.kurt()) + 3.0 if n >= 4 else 3.0  # excess kurtosis -> kurtosis

    # 다중검정 기대 최대 샤프 근사 (Bailey & López de Prado)
    if n_trials == 1:
        sr0 = 0.0
    else:
        euler_gamma = 0.5772156649
        z1 = _norm_ppf(1.0 - 1.0 / n_trials)
        z2 = _norm_ppf(1.0 - 1.0 / (n_trials * math.e))
        sr0 = ((1.0 - euler_gamma) * z1 + euler_gamma * z2) / math.sqrt(n)

    denom_sq = max(1e-12, 1.0 - skew * sr + ((kurt - 1.0) / 4.0) * (sr**2))
    z = (sr - sr0) * math.sqrt(n - 1) / math.sqrt(denom_sq)
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def _norm_ppf(p: float) -> float:
    """표준정규분포 분위수 근사 (Acklam/Beasley-Springer 범위 내 고정밀 근사)."""
    p = min(max(p, 1e-12), 1.0 - 1e-12)
    # Abramowitz & Stegun 26.2.23
    sign = 1.0 if p >= 0.5 else -1.0
    q = 1.0 - p if p >= 0.5 else p
    t = math.sqrt(-2.0 * math.log(q))
    c0, c1, c2 = 2.515517, 0.802853, 0.010328
    d1, d2, d3 = 1.432788, 0.189269, 0.001308
    val = t - (c0 + c1 * t + c2 * t * t) / (1.0 + d1 * t + d2 * t * t + d3 * t * t * t)
    return sign * val
