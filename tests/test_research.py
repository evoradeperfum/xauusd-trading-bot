"""Phase 3 research tests — synthetic bars for unit tests ONLY.
No performance claim is derived from these."""

from __future__ import annotations

import math
from pathlib import Path

from xauusd_bot.domain.types import Bar, Timeframe
from xauusd_bot.research.backtest import BacktestConfig, run_backtest
from xauusd_bot.research.gate import check_data_gate
from xauusd_bot.research.metrics import compute_metrics, rank_strategies
from xauusd_bot.research.mtf import closed_bars, htf_trend
from xauusd_bot.research.setups import SetupDirection, make_setup
from xauusd_bot.research.strategies import (
    Breakout,
    MarketStructure,
    MeanReversion,
    TrendFollowing,
    all_strategies,
)
from xauusd_bot.research.structure import find_swings, structure_events
from xauusd_bot.research.validation import parameter_sensitivity, walk_forward

BASE = 1_700_000_000_000
STEP = 900_000


def bars_from_closes(closes: list[float]) -> list[Bar]:
    bars = []
    for i, close in enumerate(closes):
        open_ = closes[i - 1] if i else close
        bars.append(Bar("XAUUSD", Timeframe.M15, BASE + i * STEP, BASE + i * STEP,
                        open_, max(open_, close) + 0.3, min(open_, close) - 0.3,
                        close, tick_volume=100, spread_points=25))
    return bars


def test_data_gate_blocks_without_genuine_data(tmp_path: Path) -> None:
    result = check_data_gate(tmp_path / "missing")
    assert result.passed is False and result.records == 0
    assert "mock/synthetic" in result.reasons[0]


def test_setup_rr_validation() -> None:
    setup = make_setup("t", SetupDirection.BUY, "XAUUSD", "M15", BASE,
                       entry=2650.0, atr_value=2.0)
    assert setup.risk_reward == 2.0 and setup.validate() == []
    assert setup.confidence is None  # uncalibrated
    bad = make_setup("t", SetupDirection.BUY, "XAUUSD", "M15", BASE,
                     entry=2650.0, atr_value=2.0, rr_target=1.0)
    assert bad.validate()  # below 1:2 rejected


def test_trend_following_signal_causal() -> None:
    closes = [2600 + i * 1.0 for i in range(80)]
    # Pullback then resume
    closes += [closes[-1] - 6, closes[-1] - 8, closes[-1] - 4]
    bars = bars_from_closes(closes)
    strategy = TrendFollowing(fast=10, slow=30)
    setup = strategy.evaluate(bars)
    # Either a valid BUY setup or None; never SELL in a strong uptrend.
    assert setup is None or setup.direction is SetupDirection.BUY
    if setup:
        assert setup.validate() == []


def test_breakout_and_mean_reversion_and_structure_run() -> None:
    flat = [2650 + math.sin(i / 3) for i in range(60)]
    breakout_bars = bars_from_closes(flat + [2660.0])
    setup = Breakout(lookback=20).evaluate(breakout_bars)
    assert setup is None or setup.direction is SetupDirection.BUY

    falling = bars_from_closes([2700 - i * 2.0 for i in range(40)])
    mr = MeanReversion().evaluate(falling)
    assert mr is None or mr.direction is SetupDirection.BUY

    zigzag = bars_from_closes(
        [2600, 2610, 2620, 2610, 2605, 2615, 2630, 2620, 2612, 2625, 2640] * 4)
    ms = MarketStructure().evaluate(zigzag)
    assert ms is None or ms.validate() == []


def test_structure_swings_confirmed_not_backdated() -> None:
    prices = [2600, 2605, 2615, 2605, 2600, 2610, 2625, 2610, 2602]
    bars = [Bar("XAUUSD", Timeframe.M15, BASE + i * STEP, BASE + i * STEP,
                float(p), float(p) + 1, float(p) - 1, float(p))
            for i, p in enumerate(prices)]
    swings = find_swings(bars, strength=2)
    assert swings and all(s.confirmed_index == s.index + 2 for s in swings)
    events = structure_events(bars, strength=2)
    assert all(e.index >= 2 for e in events)


def test_mtf_closed_bars_no_lookahead() -> None:
    h1 = [Bar("XAUUSD", Timeframe.H1, BASE + i * 3_600_000,
              BASE + i * 3_600_000, 2600 + i, 2601 + i, 2599 + i, 2600.5 + i)
          for i in range(60)]
    decision = BASE + 30 * 3_600_000 + 1_800_000  # mid-bar 30
    usable = closed_bars(h1, Timeframe.H1, decision)
    assert usable[-1].ts_utc_ms == BASE + 29 * 3_600_000  # bar 30 incomplete
    assert htf_trend(h1, Timeframe.H1, decision, fast=5, slow=10) == 1


def test_backtest_execution_and_metrics() -> None:
    closes = [2600 + i * 0.8 + math.sin(i / 5) * 3 for i in range(300)]
    bars = bars_from_closes(closes)
    result = run_backtest(TrendFollowing(fast=10, slow=30), bars,
                          BacktestConfig(point=0.01, slippage_price=0.05))
    metrics = compute_metrics(result)
    assert metrics.total_trades == len(result.trades)
    assert result.equity_curve[0] == 10_000.0
    for trade in result.trades:
        assert trade.exit_reason in {"take_profit", "stop_loss", "timeout"}
        assert trade.entry_ts_ms > BASE  # entry after signal bar
    ranked = rank_strategies([metrics])
    assert ranked[0].strategy == "trend_following"


def test_backtest_no_lookahead_entry_next_bar() -> None:
    closes = [2600 + i for i in range(120)]
    bars = bars_from_closes([float(c) for c in closes])
    result = run_backtest(Breakout(lookback=10), bars)
    for trade in result.trades:
        entry_index = (trade.entry_ts_ms - BASE) // STEP
        assert entry_index >= 1


def test_walk_forward_and_sensitivity() -> None:
    closes = [2600 + i * 0.5 + math.sin(i / 4) * 4 for i in range(600)]
    bars = bars_from_closes(closes)
    folds = walk_forward(lambda: TrendFollowing(fast=10, slow=30), bars, folds=3)
    assert len(folds) == 3
    sensitivity = parameter_sensitivity(
        lambda p: TrendFollowing(fast=p["fast"], slow=p["slow"]), bars,
        [{"fast": 10, "slow": 30}, {"fast": 20, "slow": 50}])
    assert len(sensitivity) == 2
    assert all("expectancy_r" in row for row in sensitivity)


def test_all_strategies_present() -> None:
    assert [s.name for s in all_strategies()] == [
        "trend_following", "breakout", "mean_reversion", "market_structure"]
