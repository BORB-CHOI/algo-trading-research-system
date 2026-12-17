"""계좌 자금 기준 성과 및 자본 배분 시뮬레이터 (ADR-0031, BORB-66).

기존 백테스트("돈 무한 전제")에서 나온 거래 목록에 계좌 총액, 종목당 비중,
최대 동시 보유 종목 수, (선택적) 계좌 손실 한도를 적용해 실제 계좌 자본곡선과
최대 낙폭(MDD)을 계산한다.

모든 자금 파라미터는 호출자가 넘긴다(하드코딩 금지, ADR-0009, ADR-0031).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Sequence

import pandas as pd

from src.layer2_backtest.backtest import Trade


@dataclass(frozen=True)
class CapitalConfig:
    """계좌 자본 배분 설정.

    - initial_capital: 계좌 총액 (원). 예: 20_000_000 (2,000만원)
    - position_weight: 종목당 최대 비중 (0 < w <= 1). 예: 0.10 (10%)
    - max_positions: 최대 동시 보유 종목 수. 예: 10
    - max_drawdown_stop: 계좌 손실 한도(예: 0.15 = -15% 도달 시 신규 진입 중단).
      None이면 계좌 손실 한도를 두지 않고 각 종목별 손절로만 관리한다.
    """

    initial_capital: float = 20_000_000.0
    position_weight: float = 0.10
    max_positions: int = 10
    max_drawdown_stop: float | None = None

    def __post_init__(self) -> None:
        if self.initial_capital <= 0:
            raise ValueError("initial_capital 은 0보다 커야 합니다.")
        if not (0 < self.position_weight <= 1.0):
            raise ValueError("position_weight 는 0 초과 1 이하이어야 합니다.")
        if self.max_positions < 1:
            raise ValueError("max_positions 는 1 이상이어야 합니다.")
        if self.max_drawdown_stop is not None and not (0 < self.max_drawdown_stop < 1.0):
            raise ValueError("max_drawdown_stop 은 0 초과 1 미만 또는 None 이어야 합니다.")


@dataclass(frozen=True)
class EquityPoint:
    date: pd.Timestamp
    equity: float
    cash: float
    open_positions: int
    drawdown: float  # 0.0 이하 (예: -0.05 = 고점 대비 -5%)


@dataclass
class AccountResult:
    initial_capital: float
    final_capital: float
    total_return: float
    max_drawdown: float  # 0.0 이하 (가장 깊게 빠진 비율)
    taken_trades: int
    skipped_trades: int
    max_concurrent_positions: int
    equity_curve: list[EquityPoint] = field(default_factory=list)


@dataclass(frozen=True)
class _NormTrade:
    code: str
    entry_date: pd.Timestamp
    exit_date: pd.Timestamp
    net_return: float


def _normalize(trades: Sequence[Trade | dict[str, Any]]) -> list[_NormTrade]:
    out: list[_NormTrade] = []
    for t in trades:
        if isinstance(t, Trade):
            out.append(
                _NormTrade(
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
            out.append(
                _NormTrade(
                    code=str(t.get("code", "")),
                    entry_date=pd.Timestamp(entry),
                    exit_date=pd.Timestamp(exit_),
                    net_return=float(t["net_return"]),
                )
            )
    out.sort(key=lambda x: (x.entry_date, x.exit_date, x.code))
    return out


def simulate_account(
    trades: Sequence[Trade | dict[str, Any]],
    config: CapitalConfig | None = None,
) -> AccountResult:
    """거래 목록에 계좌 자본 배분 규칙을 적용해 자본곡선과 MDD를 계산한다.

    같은 날 청산(exit)과 진입(entry)이 함께 있으면 청산으로 현금과 슬롯을 먼저 회수한 뒤
    신규 진입을 처리한다.
    """
    cfg = config or CapitalConfig()
    norm = _normalize(trades)
    if not norm:
        return AccountResult(
            initial_capital=cfg.initial_capital,
            final_capital=cfg.initial_capital,
            total_return=0.0,
            max_drawdown=0.0,
            taken_trades=0,
            skipped_trades=0,
            max_concurrent_positions=0,
            equity_curve=[],
        )

    cash = cfg.initial_capital
    peak_equity = cfg.initial_capital
    max_dd = 0.0
    taken = 0
    skipped = 0
    max_concurrent = 0
    halted = False

    # 보유 중 포지션: (exit_date, allocated_amount, net_return)
    open_positions: list[tuple[pd.Timestamp, float, float]] = []
    curve: list[EquityPoint] = []

    all_dates = sorted({t.entry_date for t in norm} | {t.exit_date for t in norm})
    entries_by_date: dict[pd.Timestamp, list[_NormTrade]] = {}
    for t in norm:
        entries_by_date.setdefault(t.entry_date, []).append(t)

    for day in all_dates:
        # 1. 당일 청산 먼저 처리 (현금·슬롯 회수)
        still_open: list[tuple[pd.Timestamp, float, float]] = []
        for exit_date, alloc, net_ret in open_positions:
            if exit_date <= day:
                cash += alloc * (1.0 + net_ret)
            else:
                still_open.append((exit_date, alloc, net_ret))
        open_positions = still_open

        # 2. 당일 신규 진입 처리
        for t in entries_by_date.get(day, ()):
            if halted or len(open_positions) >= cfg.max_positions:
                skipped += 1
                continue
            # 현재 추정 총자산 = 현금 + 보유 포지션 투입 원금
            current_equity = cash + sum(alloc for _, alloc, _ in open_positions)
            target_alloc = current_equity * cfg.position_weight
            alloc = min(target_alloc, cash)
            if alloc <= 0:
                skipped += 1
                continue
            cash -= alloc
            open_positions.append((t.exit_date, alloc, t.net_return))
            taken += 1
            if len(open_positions) > max_concurrent:
                max_concurrent = len(open_positions)

        # 3. 일자별 자본곡선 및 낙폭 기록
        equity = cash + sum(alloc for _, alloc, _ in open_positions)
        if equity > peak_equity:
            peak_equity = equity
        dd = (equity / peak_equity) - 1.0 if peak_equity > 0 else 0.0
        if dd < max_dd:
            max_dd = dd
        if cfg.max_drawdown_stop is not None and abs(dd) >= cfg.max_drawdown_stop:
            halted = True

        curve.append(
            EquityPoint(
                date=day,
                equity=equity,
                cash=cash,
                open_positions=len(open_positions),
                drawdown=dd,
            )
        )

    final_equity = cash + sum(alloc * (1.0 + ret) for _, alloc, ret in open_positions)
    total_ret = (final_equity / cfg.initial_capital) - 1.0

    return AccountResult(
        initial_capital=cfg.initial_capital,
        final_capital=final_equity,
        total_return=total_ret,
        max_drawdown=max_dd,
        taken_trades=taken,
        skipped_trades=skipped,
        max_concurrent_positions=max_concurrent,
        equity_curve=curve,
    )
