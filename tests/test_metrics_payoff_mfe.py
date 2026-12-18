"""손익비(payoff_ratio) 및 최대 이익·손실 폭(MFE·MAE) 집계 검증 (BORB-100)."""

from __future__ import annotations

import pandas as pd
import pytest

from src.layer2_backtest.backtest import Trade
from src.layer2_backtest.runner import _aggregate, aggregate_returns


def test_aggregate_returns_payoff_and_mfe_mae() -> None:
    m = aggregate_returns(
        [0.10, 0.20, -0.05, -0.10],
        mfes=[0.15, 0.25, 0.02, 0.01],
        maes=[-0.02, -0.03, -0.08, -0.12],
    )
    assert m["n_trades"] == 4
    assert m["avg_win"] == pytest.approx(0.15)
    assert m["avg_loss"] == pytest.approx(-0.075)
    assert m["payoff_ratio"] == pytest.approx(2.0)
    assert m["avg_mfe"] == pytest.approx((0.15 + 0.25 + 0.02 + 0.01) / 4)
    assert m["avg_mae"] == pytest.approx((-0.02 - 0.03 - 0.08 - 0.12) / 4)


def test_aggregate_returns_payoff_none_when_no_losses_or_no_wins() -> None:
    assert aggregate_returns([])["payoff_ratio"] is None
    assert aggregate_returns([0.10, 0.05])["payoff_ratio"] is None
    assert aggregate_returns([-0.10, -0.05])["payoff_ratio"] is None


def test_aggregate_trades_carries_mfe_mae() -> None:
    ts = pd.Timestamp("2025-01-02")
    trades = [
        Trade(
            code="005930",
            signal_date=ts,
            entry_date=ts,
            exit_date=ts,
            entry_price=100.0,
            exit_price=110.0,
            gross_return=0.10,
            net_return=0.095,
            mfe=0.14,
            mae=-0.03,
        ),
        Trade(
            code="000660",
            signal_date=ts,
            entry_date=ts,
            exit_date=ts,
            entry_price=100.0,
            exit_price=95.0,
            gross_return=-0.05,
            net_return=-0.055,
            mfe=0.04,
            mae=-0.09,
        ),
    ]
    m = _aggregate(trades)
    assert m["payoff_ratio"] == pytest.approx(0.095 / 0.055)
    assert m["avg_mfe"] == pytest.approx(0.09)
    assert m["avg_mae"] == pytest.approx(-0.06)
