# Component Interaction and Failure Handling

**Date:** 2026-12-27 · Design only; execution stage is specified, not implemented in this phase.
Component diagram: `05_System_Component_Diagram.md` (+ SVG). This document adds the data-flow sequence and per-stage failure behaviour.

## 1. Complete data flow

```
MT5 Terminal (Exness)
  → MT5Gateway            (poll ticks/bars; account; positions; specs)
  → MarketDataService     (normalise to UTC; staleness check)
  → Data Validation       (schema, monotonicity, duplicates, gaps, outliers)
  → Storage               (Parquet ticks/bars; SQLite state/audit)
  → MarketAnalysis        (ATR, sessions, regimes, spread statistics)
  → Strategy              (closed bars only; deterministic; Signal | None)
  → SignalGenerator       (signal_id, dedupe registry, expiry)
  → Risk Engine           (checks R-01…R-13; approve with token, or reject with code)
  → Execution Gateway     (future/demo: order_check → order_send → reconcile)
  → PositionManager       (broker truth reconciliation; exposure feedback to Risk)
  → PerformanceMonitor    (metrics, drawdown, confidence intervals)
```

Research plane (backtest/measurement) consumes stored files through SimGateway and the same analysis/strategy/risk code; it has no path to the terminal.

```mermaid
sequenceDiagram
    participant MT5 as MT5 Terminal
    participant GW as MT5Gateway
    participant MD as MarketData + Validation
    participant AN as Analysis
    participant ST as Strategy
    participant RK as Risk Engine
    participant EX as Execution (future)
    loop every poll cycle
        GW->>MT5: symbol_info_tick / copy_rates (closed bars)
        MT5-->>GW: tick / bars (server time)
        GW->>MD: normalised Tick/Bar (UTC + raw server time)
        MD->>MD: validate; quarantine bad records; store
        MD->>AN: validated closed bars
        AN->>ST: context (closed bars, indicators, account state)
        ST-->>RK: Signal or None
        RK->>RK: checks R-01..R-13
        alt rejected
            RK-->>RK: audit-log rejection code; cycle ends
        else approved
            RK->>EX: OrderIntent + approval token
            EX->>MT5: order_check, then order_send (demo step only)
            MT5-->>EX: result / retcode
            EX->>EX: reconcile vs positions/history
        end
    end
```

## 2. Failure handling and logging per stage

| Stage | Failure | Behaviour | Logged |
|---|---|---|---|
| Gateway connect | Terminal down / wrong account / not logged in | Refuse to start or suspend signals; backoff reconnect; full re-verification | ERROR + alert |
| Gateway poll | Disconnect mid-run | No new signals; existing (future) positions keep server SL/TP; reconcile on reconnect | ERROR + alert |
| Market data | Stale tick, ask < bid, non-positive price | Suspend signal evaluation; record quarantined | WARN/ERROR |
| Validation | Duplicate, gap, outlier bar/tick | Quarantine record with reason; gap report; never fabricate | WARN + data-quality metric |
| Storage | Disk full / write error | Halt collection cleanly; do not trade on unstored state; alert | CRITICAL + alert |
| Analysis | Insufficient warm-up bars | Strategy not evaluated; state = WARMING_UP | INFO |
| Strategy | Exception in evaluate() | Catch at boundary; signal = None for that cycle; error counted; repeated errors halt | ERROR + alert |
| Signal | Duplicate signal_id / expired | Drop silently for trading, audit-log the drop | INFO (audit) |
| Risk engine | Any R-check fails | Reject with code; no partial approval; halt-type failures latch until manual resume | INFO/WARN (audit) + alert for halts |
| Execution (future) | Rejection retcode | Record, no retry of same signal | WARN (audit) |
| Execution (future) | Ambiguous send result | Reconcile positions/history first; never blind-retry | ERROR + alert |
| PositionManager | Unknown/manual position found | Count toward exposure; never modify; alert | WARN + alert |
| Spec snapshot | Material spec change detected | Pause, alert, require review before resuming | WARN + alert |
| Clock | NTP drift / offset step change | Log event; re-estimate offset; fail closed if uncertainty high | WARN |
| Process | Crash / PC sleep / power loss | Restart: reload SQLite state, reconcile with broker, risk state (daily loss etc.) persists | INFO on recovery + audit |

Rules that hold at every stage: failures are logged with UTC timestamp and stage; silent empty results are forbidden (an empty list must mean "verified none", never "error swallowed"); the risk engine and kill switch can halt the pipeline at any point; resuming after a risk halt is always a deliberate manual action.
