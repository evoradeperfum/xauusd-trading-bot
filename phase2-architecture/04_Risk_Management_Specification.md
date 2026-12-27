# Risk Management Specification

**Date:** 2026-12-27 · **Status:** Architecture validated 2026-12-27 — limit *values* below remain **proposed defaults for your approval** (decision D2), not yet active. No trading of any kind is enabled by this document.

## 1. Principles

1. Capital preservation outranks every return target, including 85% / 1:2.
2. RiskManager is an independent veto layer; strategy code cannot bypass it (TradeExecutor requires its approval token).
3. Every position has server-side SL/TP from the moment it opens.
4. Limits are enforced in code and persisted in SQLite, so restarts cannot reset a daily loss.
5. After any risk halt, resuming requires a deliberate manual action. The bot never talks itself back into trading.

## 2. Forbidden by construction

- **No martingale / no grid recovery / no loss-based lot increases.** The sizing function's inputs are only: current equity, configured risk %, stop distance, and retrieved contract specs. It has no access to previous trade outcomes, so doubling after a loss is not merely discouraged — it is unrepresentable. Adding such behaviour would require changing the RiskManager interface, which is a design change requiring your explicit approval.
- **No averaging down** into a losing position; **no removing/widening a stop** to avoid a loss (stop may only move to reduce risk, under approved rules).
- **No trading without a stop**, no "mental stops", no hedging-as-recovery.

## 3. Position sizing

```
risk_amount   = equity × risk_pct
loss_per_lot  = stop_distance_price / tick_size × tick_value   (retrieved specs)
size_lots     = floor_to_volume_step(risk_amount / loss_per_lot)
```

- Always round **down** to the broker volume step; if the result is below `volume_min`, the trade is **rejected** (never rounded up into excess risk).
- Cross-checked with `order_calc_profit`/`order_calc_margin` before sending; mismatch beyond tolerance = reject + alert.
- Margin check: required margin must leave free-margin buffer above a configured floor; leverage is treated as a margin mechanic, never as a reason to size up.
- Worked examples will be produced only after the probe returns real tick size/value — no illustrative numbers are treated as specs.

## 4. Proposed default limits (approve / adjust)

| Limit | Proposed default | Rationale |
|---|---|---|
| Risk per trade | 0.25% of equity (demo phase) | Survival while measuring; can revisit with evidence |
| Max open positions | 1 | Single instrument; no correlated stacking |
| Max trades per day | 3 | Prevents overtrading/churn; strategy-dependent later |
| Max daily loss | 1% of day-start equity → halt for the day | ~4 full-risk losses ends the day |
| Max weekly loss | 2.5% → halt for the week | Circuit breaker against regime mismatch |
| Max drawdown from peak equity | 5% → full halt, manual review | System-level stop; resume only after review |
| Max consecutive losses | 5 → halt + review | Detects broken assumptions early |
| Spread gate | Reject if current spread > p90 of measured spread for that session (from measurement stage) | Avoids news/rollover cost blowouts |
| Stop distance floor | Stop must be ≥ a multiple of current spread (proposed ≥ 5× spread) | Otherwise costs dominate the R |
| News blackout | No new entries in a window around CPI/NFP/FOMC/PCE (proposed ±15 min, tune with data) | Spread/slippage/gap risk |
| Session restriction | Configurable allowed sessions (default: to be set from measurement report) | Trade only measured-liquidity hours |
| Minimum R:R | 1:2 planned (target distance ≥ 2× stop distance), per your requirement | Recorded as planned R:R; realised R reported honestly |

Daily/weekly boundaries are defined in UTC and persisted; day-start equity is recorded at the boundary, not at bot startup.

## 5. Failure and emergency handling

- **Connection failure:** no new orders; alert; reconnect with backoff; reconcile positions/orders/account before resuming; if reconciliation finds unknown positions, count them toward limits and alert (never auto-close manual trades).
- **Terminal/PC failure:** server-side SL/TP remain active; watchdog heartbeat absence is detectable from the research side; on restart, full reconciliation + risk-state reload before any signal processing.
- **Ambiguous order result:** never blind-retry; reconcile first (see MT5 plan).
- **Emergency shutdown:** kill-switch file (`STOP` file in bot directory), config flag, and risk-limit breach all halt new orders immediately. A separate explicit command closes bot positions if you choose; halting and flattening are distinct actions.
- **Spec change detection:** if retrieved specs (swap, margin, stops level) change vs the stored snapshot, log + alert; material changes pause trading pending review.
- **Clock drift / stale ticks:** tick age beyond threshold = no trading; NTP drift logged.

## 6. Demo-to-live gates (future, for approval now)

1. Probe + data collection + measurement report reviewed.
2. Backtester validated (cost model vs demo fills; no-lookahead tests).
3. Strategy (Phase 3+) passes pre-registered out-of-sample criteria.
4. Demo forward-test: minimum sample and duration agreed in advance; realised slippage/spread vs model within tolerance; zero safety-limit violations; zero duplicate/orphan orders.
5. Only then: explicit written approval to enable live, smallest risk settings, Windows VPS strongly recommended over a home PC.
