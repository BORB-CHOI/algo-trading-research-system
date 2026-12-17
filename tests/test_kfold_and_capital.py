"""연도 단위 K겹 검증(ADR-0029) 및 계좌 자금 성과(ADR-0031) 단위 테스트."""

from __future__ import annotations

import pandas as pd
import pytest

from src.layer2_backtest.backtest import Trade
from src.layer2_backtest.capital import CapitalConfig, simulate_account
from src.layer2_backtest.kfold import deflated_sharpe_ratio, split_yearly_folds


def _trade(code: str, entry: str, exit_: str, ret: float) -> Trade:
    e = pd.Timestamp(entry)
    return Trade(
        code=code,
        signal_date=e - pd.Timedelta(days=1),
        entry_date=e,
        exit_date=pd.Timestamp(exit_),
        entry_price=10_000.0,
        exit_price=10_000.0 * (1.0 + ret),
        gross_return=ret,
        net_return=ret,
    )


def test_yearly_kfold_preserves_year_order_and_marks_unreliable() -> None:
    trades = [
        _trade("000001", "2023-10-05", "2023-10-12", 0.05),
        _trade("000002", "2024-03-10", "2024-03-20", -0.02),
        _trade("000003", "2025-05-01", "2025-05-10", 0.10),
    ]
    folds = split_yearly_folds(trades, k=3)
    assert [f.test_years for f in folds] == [(2023,), (2024,), (2025,)]
    assert all(f.test_trades == 1 for f in folds)
    assert all(f.reliable is False for f in folds)  # N < 30


def test_yearly_kfold_purge_and_embargo() -> None:
    # 2023-12-28 진입 -> 2024-01-05 청산 (2024년 겹과 보유 기간이 겹쳐 purge 대상)
    # 2025-01-03 진입 -> 2024년 겹 종료 직후 5일 이내라 embargo 대상
    trades = [
        _trade("A", "2023-06-01", "2023-06-10", 0.03),
        _trade("B", "2023-12-28", "2024-01-05", 0.04),
        _trade("C", "2024-06-01", "2024-06-10", 0.05),
        _trade("D", "2025-01-03", "2025-01-10", 0.02),
        _trade("E", "2025-06-01", "2025-06-10", 0.01),
    ]
    folds = split_yearly_folds(trades, k=3, purge=True, embargo_days=5)
    fold_2024 = next(f for f in folds if f.test_years == (2024,))
    assert fold_2024.test_trades == 1  # C
    assert fold_2024.purged_trades == 1  # B
    assert fold_2024.embargoed_trades == 1  # D
    assert fold_2024.train_trades == 2  # A, E


def test_deflated_sharpe_penalizes_more_trials() -> None:
    rets = [0.02, 0.03, -0.01, 0.04, 0.01, 0.02, -0.005, 0.03] * 4
    dsr_1 = deflated_sharpe_ratio(rets, n_trials=1)
    dsr_50 = deflated_sharpe_ratio(rets, n_trials=50)
    assert dsr_1 is not None and dsr_50 is not None
    assert 0.0 <= dsr_50 < dsr_1 <= 1.0


def test_account_capital_owner_config_20m_10pct_max10_no_stop() -> None:
    # 오너 결정: 총액 2,000만원, 종목당 10%, 최대 10종목 동시 보유, 계좌 손실 한도 없음
    cfg = CapitalConfig(
        initial_capital=20_000_000.0,
        position_weight=0.10,
        max_positions=10,
        max_drawdown_stop=None,
    )
    # 같은 날 12종목 진입 시도 -> 10종목만 체결되고 2종목은 건너뜀
    trades = [
        _trade(f"{i:06d}", "2024-02-01", "2024-02-10", 0.10)
        for i in range(12)
    ]
    res = simulate_account(trades, cfg)
    assert res.taken_trades == 10
    assert res.skipped_trades == 2
    assert res.max_concurrent_positions == 10
    # 10종목 각 200만원(총 2,000만원) * +10% = 2,200만원
    assert res.final_capital == pytest.approx(22_000_000.0)
    assert res.total_return == pytest.approx(0.10)
    assert res.max_drawdown == pytest.approx(0.0)


def test_account_capital_mdd_and_slot_reuse_after_exit() -> None:
    cfg = CapitalConfig(
        initial_capital=20_000_000.0,
        position_weight=0.10,
        max_positions=1,
        max_drawdown_stop=None,
    )
    trades = [
        _trade("000001", "2024-01-02", "2024-01-10", -0.50),  # 200만원 -> 100만원 (-5% 계좌)
        _trade("000002", "2024-01-10", "2024-01-20", 0.10),  # 같은 날 청산 후 슬롯 재사용
    ]
    res = simulate_account(trades, cfg)
    assert res.taken_trades == 2
    assert res.skipped_trades == 0
    assert res.max_drawdown == pytest.approx(-0.05)
    # 1,900만원의 10%(190만원)에 +10% = +19만원 -> 최종 1,919만원
    assert res.final_capital == pytest.approx(19_190_000.0)
