# Strategy Research
## Audit (2026-12-27)
Implemented before Phase 3: read-only MT5 gateway + probe (mock-tested),
market-data collector/storage/quality, causal features, sessions,
chronological splits, remote agent, dashboard. Pending: actual Windows
MT5 probe/collection — **no genuine historical data exists yet**.

## Data validation gate: FAILED (no data)
`xauusd-bot backtest` → gate `passed:false, records:0`. Research
pipeline stops; no performance numbers are produced from mock/synthetic
data. Gate checks: store exists, demo M15 bars present, ≥5000 records,
OHLC/duplicate integrity, spread availability, env separation.

## Research principles
85% win rate at 1:2 is a target, not a promise (Phase 1 verdict:
breakeven 33.3%, 85% ⇒ +1.55R/trade, almost certainly unrealistic).
Strategies are judged by out-of-sample expectancy after costs,
drawdown, profit factor, consistency — never win rate alone.
