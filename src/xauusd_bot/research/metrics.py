"""Performance metrics. Expectancy first; win rate alone never passes."""
from __future__ import annotations

import statistics
from dataclasses import asdict, dataclass

from xauusd_bot.research.backtest import BacktestResult


@dataclass
class PerformanceMetrics:
    strategy: str
    total_trades: int = 0
    wins: int = 0
    losses: int = 0
    win_rate: float = 0.0
    average_win: float = 0.0
    average_loss: float = 0.0
    avg_risk_reward: float = 0.0
    profit_factor: float = 0.0
    expectancy: float = 0.0
    expectancy_r: float = 0.0
    max_drawdown_pct: float = 0.0
    max_consecutive_losses: int = 0
    avg_holding_bars: float = 0.0
    net_return_pct: float = 0.0

    def to_dict(self) -> dict:
        return asdict(self)


def compute_metrics(result: BacktestResult, initial_equity: float = 10_000.0) -> PerformanceMetrics:
    trades = result.trades
    metrics = PerformanceMetrics(strategy=result.strategy, total_trades=len(trades))
    if not trades:
        return metrics
    wins = [t for t in trades if t.pnl > 0]
    losses = [t for t in trades if t.pnl <= 0]
    metrics.wins, metrics.losses = len(wins), len(losses)
    metrics.win_rate = len(wins) / len(trades)
    metrics.average_win = statistics.fmean([t.pnl for t in wins]) if wins else 0.0
    metrics.average_loss = statistics.fmean([t.pnl for t in losses]) if losses else 0.0
    metrics.avg_risk_reward = statistics.fmean(
        [abs(t.take_profit - t.entry) / abs(t.entry - t.stop_loss)
         for t in trades if t.entry != t.stop_loss])
    gross_profit = sum(t.pnl for t in wins)
    gross_loss = abs(sum(t.pnl for t in losses))
    metrics.profit_factor = gross_profit / gross_loss if gross_loss > 0 else float("inf")
    metrics.expectancy = statistics.fmean([t.pnl for t in trades])
    metrics.expectancy_r = statistics.fmean([t.r_multiple for t in trades])
    peak, max_dd = result.equity_curve[0], 0.0
    for value in result.equity_curve:
        peak = max(peak, value)
        if peak > 0:
            max_dd = max(max_dd, (peak - value) / peak)
    metrics.max_drawdown_pct = max_dd * 100
    streak = worst = 0
    for trade in trades:
        streak = streak + 1 if trade.pnl <= 0 else 0
        worst = max(worst, streak)
    metrics.max_consecutive_losses = worst
    metrics.avg_holding_bars = statistics.fmean([t.holding_bars for t in trades])
    metrics.net_return_pct = (result.final_equity - initial_equity) / initial_equity * 100
    return metrics


def rank_strategies(metrics: list[PerformanceMetrics]) -> list[PerformanceMetrics]:
    """Rank by expectancy (R), then profit factor, then drawdown.
    Only meaningful on genuine out-of-sample data."""
    return sorted(metrics, key=lambda m: (-m.expectancy_r, -m.profit_factor,
                                          m.max_drawdown_pct))
