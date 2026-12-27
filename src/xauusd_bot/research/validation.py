"""Walk-forward, sensitivity, baseline. Test set stays untouched until
selection is complete — these helpers operate on train/validation only."""
from __future__ import annotations

from collections.abc import Callable

from xauusd_bot.domain.types import Bar
from xauusd_bot.research.backtest import BacktestConfig, run_backtest
from xauusd_bot.research.metrics import PerformanceMetrics, compute_metrics


def walk_forward(strategy_factory: Callable[[], object], bars: list[Bar],
                 folds: int = 4, embargo_bars: int = 20,
                 config: BacktestConfig | None = None) -> list[PerformanceMetrics]:
    """Expanding-window folds: evaluate each fold's unseen segment only."""
    if folds < 1 or len(bars) < (folds + 1) * 50:
        return []
    segment = len(bars) // (folds + 1)
    results = []
    for fold in range(folds):
        test_start = segment * (fold + 1) + embargo_bars
        test_end = min(len(bars), segment * (fold + 2))
        if test_start >= test_end:
            continue
        # Warm-up context included; trades only count in the unseen segment
        # because strategy sees bars sequentially (causal by construction).
        result = run_backtest(strategy_factory(), bars[:test_end], config)
        fold_trades = [t for t in result.trades
                       if t.entry_ts_ms >= bars[test_start].ts_utc_ms]
        result.trades = fold_trades
        results.append(compute_metrics(result))
    return results


def parameter_sensitivity(factory: Callable[[dict], object], bars: list[Bar],
                          grid: list[dict],
                          config: BacktestConfig | None = None) -> list[dict]:
    out = []
    for params in grid:
        result = run_backtest(factory(params), bars, config)
        metrics = compute_metrics(result)
        out.append({"params": params, "expectancy_r": metrics.expectancy_r,
                    "trades": metrics.total_trades,
                    "max_drawdown_pct": metrics.max_drawdown_pct})
    return out


class BuyAndHoldBaseline:
    """Simple baseline: one long setup at start, wide ATR stop."""
    name = "buy_and_hold_baseline"
    version = "0.1.0"

    def evaluate(self, bars: list[Bar]):
        from xauusd_bot.analysis.features import atr
        from xauusd_bot.research.setups import SetupDirection, make_setup
        if len(bars) != 30:
            return None
        atr_value = atr(bars, 14)[-1]
        if not atr_value:
            return None
        return make_setup(self.name, SetupDirection.BUY, bars[-1].symbol,
                          bars[-1].timeframe.value, bars[-1].ts_utc_ms,
                          bars[-1].close, atr_value, sl_atr_mult=50.0,
                          rr_target=2.0, reasons=("baseline",))
