# System Component Diagram

**Date:** 2026-12-27 · Design only. A rendered version is in `system_component_diagram.svg` in this folder.

```mermaid
flowchart TB
    subgraph WIN["Execution plane — Windows 11 (later: Windows VPS)"]
        MT5["MT5 Terminal<br/>(Exness account, logged in by user)"]
        subgraph BOT["Python bot — modular monolith, one process"]
            GW["MT5Gateway<br/>(only module importing MetaTrader5)"]
            MD["MarketData<br/>ticks + bars, validation"]
            MA["MarketAnalysis<br/>ATR, sessions, regimes, spread stats"]
            SE["StrategyEngine<br/>interface only in Phase 2"]
            SG["SignalGenerator<br/>deterministic signal_id, dedupe"]
            RM["RiskManager<br/>sizing + limits + veto + kill switch"]
            TE["TradeExecutor<br/>order_check → order_send"]
            PM["PositionManager<br/>reconciliation vs broker truth"]
            LOG["Logging / Audit"]
        end
        SQL[("SQLite<br/>signals, orders, risk state, audit")]
        PAR[("Parquet<br/>ticks + bars")]
    end

    subgraph RES["Research plane — anywhere (files only, no live control)"]
        BT["BacktestingEngine<br/>SimGateway fills, costs, walk-forward"]
        MEAS["Measurement tools<br/>volatility, sessions, spread, slippage"]
        PERF["PerformanceMonitor<br/>expectancy, drawdown, CIs"]
        REP["Reports"]
    end

    MT5 <-->|"polling: symbol_info_tick, copy_rates/ticks,<br/>positions_get, order_send"| GW
    GW --> MD --> MA --> SE --> SG --> RM
    RM -->|"approved OrderIntent only"| TE --> GW
    GW --> PM
    PM --> RM
    MD --> PAR
    SG --> SQL
    RM --> SQL
    TE --> SQL
    BOT --> LOG --> SQL
    PAR --> BT
    PAR --> MEAS
    SQL --> PERF
    BT --> PERF --> REP
    MEAS --> REP
```

Key properties visible in the diagram:

- **One gateway:** only `MT5Gateway` touches the terminal; everything else is testable offline.
- **RiskManager sits between every signal and the executor** — there is no path around it.
- **PositionManager feeds broker truth back into RiskManager** (exposure, unknown/manual positions).
- **Research plane consumes files only** — backtests can never place orders, and the same strategy/risk code runs in both planes via `SimGateway` vs `MT5Gateway`.
- **SQLite + Parquet are the memory** — restart recovery does not depend on RAM.
