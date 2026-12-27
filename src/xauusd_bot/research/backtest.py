"""Event-driven backtester. Research simulation only — no live execution.

Rules: signal on closed bar i, entry at bar i+1 open (no same-bar
look-ahead); intrabar SL/TP ambiguity resolves SL-first (conservative);
spread cost from bar spread_points * point (point supplied from actual
specs by caller — never hardcoded here); slippage configurable in price
units; fixed fractional risk sizing, never increased after losses.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from xauusd_bot.domain.types import Bar
from xauusd_bot.research.setups import SetupDirection, TradeSetup


@dataclass(frozen=True)
class BacktestConfig:
    initial_equity: float = 10_000.0
    risk_fraction: float = 0.0025
    point: float = 0.01  # MUST be replaced with retrieved spec value
    slippage_price: float = 0.0
    max_holding_bars: int = 96


@dataclass(frozen=True)
class TradeRecord:
    strategy: str
    direction: str
    entry_ts_ms: int
    exit_ts_ms: int
    entry: float
    exit: float
    stop_loss: float
    take_profit: float
    units: float
    pnl: float
    r_multiple: float
    exit_reason: str  # take_profit | stop_loss | timeout
    holding_bars: int


@dataclass
class BacktestResult:
    strategy: str
    trades: list[TradeRecord] = field(default_factory=list)
    equity_curve: list[float] = field(default_factory=list)
    final_equity: float = 0.0


def run_backtest(strategy, bars: list[Bar],
                 config: BacktestConfig | None = None) -> BacktestResult:
    cfg = config or BacktestConfig()
    result = BacktestResult(strategy=strategy.name, final_equity=cfg.initial_equity)
    equity = cfg.initial_equity
    result.equity_curve.append(equity)
    i = 0
    while i < len(bars) - 1:
        setup: TradeSetup | None = strategy.evaluate(bars[:i + 1])
        if setup is None or setup.validate():
            i += 1
            continue
        entry_bar = bars[i + 1]
        spread_cost = entry_bar.spread_points * cfg.point
        if setup.direction is SetupDirection.BUY:
            entry = entry_bar.open + spread_cost / 2 + cfg.slippage_price
            # Shift levels by entry slippage delta to preserve distances.
            delta = entry - setup.entry
            sl, tp = setup.stop_loss + delta, setup.take_profit + delta
        else:
            entry = entry_bar.open - spread_cost / 2 - cfg.slippage_price
            delta = entry - setup.entry
            sl, tp = setup.stop_loss + delta, setup.take_profit + delta
        risk_distance = abs(entry - sl)
        if risk_distance <= 0:
            i += 1
            continue
        units = (equity * cfg.risk_fraction) / risk_distance
        exit_price, exit_reason, exit_index = None, "timeout", min(
            len(bars) - 1, i + 1 + cfg.max_holding_bars)
        for j in range(i + 1, min(len(bars), i + 2 + cfg.max_holding_bars)):
            bar = bars[j]
            if setup.direction is SetupDirection.BUY:
                if bar.low <= sl:
                    exit_price, exit_reason, exit_index = sl, "stop_loss", j
                    break
                if bar.high >= tp:
                    exit_price, exit_reason, exit_index = tp, "take_profit", j
                    break
            else:
                if bar.high >= sl:
                    exit_price, exit_reason, exit_index = sl, "stop_loss", j
                    break
                if bar.low <= tp:
                    exit_price, exit_reason, exit_index = tp, "take_profit", j
                    break
        if exit_price is None:
            exit_price = bars[exit_index].close
        direction_sign = 1 if setup.direction is SetupDirection.BUY else -1
        pnl = direction_sign * (exit_price - entry) * units
        equity += pnl
        result.trades.append(TradeRecord(
            strategy=strategy.name, direction=setup.direction.value,
            entry_ts_ms=entry_bar.ts_utc_ms, exit_ts_ms=bars[exit_index].ts_utc_ms,
            entry=entry, exit=exit_price, stop_loss=sl, take_profit=tp,
            units=units, pnl=pnl, r_multiple=pnl / (equity - pnl) / cfg.risk_fraction
            if equity - pnl > 0 else 0.0,
            exit_reason=exit_reason, holding_bars=exit_index - i))
        result.equity_curve.append(equity)
        i = exit_index + 1  # one position at a time
    result.final_equity = equity
    return result
