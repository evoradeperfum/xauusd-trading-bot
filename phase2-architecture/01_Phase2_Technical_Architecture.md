# Phase 2 — XAUUSD Automated Trading Bot: Technical Architecture

**Date:** 2026-12-27 · **Status:** Architecture validated 2026-12-27 (audit doc 07; specs doc 08). No code implemented, no strategy, no live/demo trading.
**Stack (user-specified):** Exness broker · MetaTrader 5 terminal · XAUUSD · Windows 11 · Python
**Phase 1 basis:** `~/workspace/xauusd-phase1-research/` (10 documents). Key inherited conclusions: retail XAUUSD is a broker CFD with no true volume; 85% win rate at 1:2 R:R (+1.55R/trade) is almost certainly unrealistic as stated and is treated only as a measured research target; broker specs must be retrieved, never assumed.

> Educational/engineering design only, not financial advice. Leveraged CFD trading carries high risk of loss.

---

## 1. The one hard constraint that shapes everything

The official `MetaTrader5` Python package is **Windows-only** (PyPI wheels are `win_amd64` only) and talks to a locally running MT5 terminal on the same machine [1][2]. Consequences:

- The bot's live process must run on your Windows 11 PC now, and on a **Windows VPS** later if it ever trades unattended. It cannot run on this Linux workspace, and community Wine/remote bridges are explicitly **not** used for execution (extra unsupported layers between the bot and the broker).
- Research, backtesting, and data analysis can run anywhere (including here) because they consume exported files, not the live terminal.
- Therefore the system is split into two planes that only exchange files/data, never live control:
  - **Execution plane (Windows):** MT5 terminal + Python bot process.
  - **Research plane (anywhere):** historical data store, measurement tools, backtester, reports.

## 2. Architectural style: modular monolith, ports & adapters

One Python process on Windows, internally modular. Not microservices: a single instrument, a single broker account, and a single machine gain nothing from networked services and would gain failure modes (partial outages, message loss, clock skew between services).

The critical boundary is a **BrokerGateway interface** with two implementations:

| Implementation | Used for | Behaviour |
|---|---|---|
| `MT5Gateway` | Demo/live on Windows | Wraps the official `MetaTrader5` package; the *only* module allowed to import it |
| `SimGateway` | Backtests, unit tests | Fills orders from historical bid/ask data with modelled spread/slippage/commission/swap |

Strategy, risk, and position-management code talks only to the interface, so **the exact code that backtests is the code that would trade**. This is the single most important anti-self-deception feature in the design: no separate "backtest version" of the logic.

All MT5 calls are funnelled through one gateway object used from one thread (polling loop). The Python package offers polling functions (`symbol_info_tick`, `copy_rates_*`, `copy_ticks_*`, `positions_get`) — there is no push/OnTick callback into Python — so the design is a disciplined polling loop, not event callbacks from the terminal [2][3].

## 3. Modules

```
xauusd_bot/
  config/          # typed config (pydantic), secrets via environment, never in git
  gateway/         # BrokerGateway interface, MT5Gateway, SimGateway, spec probe
  market_data/     # tick/bar collection, validation, storage writers/readers
  analysis/        # indicators, ATR/volatility, sessions, regimes, spread stats
  strategy/        # StrategyEngine: pure functions bars+state -> Signal|None (EMPTY in Phase 2)
  signals/         # SignalGenerator: deduplication, signal registry, expiry
  risk/            # RiskManager: sizing, limits, kill switches (veto power over everything)
  execution/       # TradeExecutor: order construction, send, ambiguous-result handling
  positions/       # PositionManager: reconciliation, SL/TP checks, exit rules
  backtest/        # BacktestingEngine: event loop over historical data via SimGateway
  performance/     # metrics, expectancy, CIs, reports
  logging_/        # structured JSON logs, audit trail
  app/             # composition root, main loop, watchdog, CLI (probe/collect/measure/backtest/run)
```

### Module responsibilities and contracts

**MarketData** — Polls ticks (`symbol_info_tick`) and closed bars (`copy_rates_from_pos`); backfills history (`copy_rates_range`, `copy_ticks_range`) [3]. Emits normalised records: UTC epoch milliseconds, raw server time, bid, ask, spread. Validates before storage (Section: data plan). Knows nothing about strategy.

**MarketAnalysis** — Pure computations over stored/live bars: ATR, realised volatility, session ranges (Asian/London/New York in UTC), trend/momentum measures, regime labels, spread/slippage statistics. Every measure is a pure function with unit tests; the same functions run live and in backtest.

**StrategyEngine** — Interface only in Phase 2: `evaluate(context) -> Signal | None`, where context contains closed bars, analysis output, and account/position state. **No strategy is implemented in Phase 2.** Later strategies must be deterministic pure functions of their inputs (no hidden state, no wall-clock reads) so backtests are reproducible.

**SignalGenerator** — Wraps strategy output: assigns a deterministic `signal_id` (hash of strategy version + symbol + timeframe + bar time + direction), checks the signal registry so the same signal can never fire twice (restart-safe), applies expiry (a signal is valid only for the bar it was generated on, unless a later design says otherwise).

**RiskManager** — Independent veto layer between signals and execution. Computes position size from equity, risk %, and stop distance using **retrieved** contract specs; enforces every limit in the risk specification; can halt all trading. It receives no input about previous trade outcomes for sizing purposes — martingale/grid recovery are impossible by construction, not just by policy (see risk spec).

**TradeExecutor** — Builds the MT5 order request (symbol, volume, type, price, SL, TP, deviation, magic number, comment encoding the signal_id), runs `order_check` first, then `order_send`. Handles the dangerous case: a send that returns failure/None may still have placed the order — the executor must reconcile against `positions_get`/`history_deals_get` before any retry, and **never blindly retries** [3].

**PositionManager** — Continuously reconciles bot state with broker state (`positions_get` is ground truth, local DB is a cache). Verifies every open position has server-side SL/TP, applies approved exit rules, detects positions it did not open (manual trades) and leaves them alone while counting them toward exposure limits.

**BacktestingEngine** — Event-driven replay: feeds historical ticks/bars through MarketAnalysis → StrategyEngine → SignalGenerator → RiskManager → SimGateway in timestamp order, with the cost model from measured data. Supports in-sample / out-of-sample splits and walk-forward windows as first-class run configurations, with a locked holdout set.

**PerformanceMonitor** — Computes win rate, expectancy (R and currency), profit factor, max drawdown, average R, sample size, and confidence intervals (Wilson interval for win rate; bootstrap for expectancy). Reports prediction accuracy, setup accuracy, and trade win rate as three separate numbers, per Phase 1 definitions.

**Logging** — Structured JSON logs (one event per line: timestamp UTC, module, event type, signal_id/ticket where relevant), rotating files, plus an append-only audit table in SQLite for every signal, risk decision (approve/veto + reason), order request/response, and state change. If it isn't in the audit log, it didn't happen.

## 4. How modules communicate

- **In-process, typed dataclasses** — `Tick`, `Bar`, `Signal`, `RiskDecision`, `OrderIntent`, `Fill`, `PositionSnapshot`. No dicts crossing module boundaries; no shared mutable global state.
- **One direction of flow per cycle:** MarketData → MarketAnalysis → StrategyEngine → SignalGenerator → RiskManager → TradeExecutor → PositionManager → PerformanceMonitor. RiskManager can veto; nothing can bypass it — TradeExecutor accepts only an `OrderIntent` carrying a RiskManager approval token.
- **Persistence as the memory:** SQLite (operational state: signals, orders, risk state, audit) + Parquet files (ticks/bars). On restart the bot rebuilds state from SQLite + broker reconciliation, not from RAM.
- **Main loop:** fixed-cadence poll (e.g. every 250–1000 ms for ticks; bar-close detection for signals), with a watchdog heartbeat file. If the loop stalls or the terminal disconnects: no new trades, existing positions keep their server-side SL/TP, alert raised, controlled reconnect with backoff, full reconciliation before trading resumes.

## 5. Safety architecture (summary; full spec in `04_Risk_Management_Specification.md`)

- No martingale, no grid, no loss-based lot increases — enforced structurally in the sizing function signature.
- Hard limits: risk per trade, max daily loss, max weekly loss, max total drawdown from peak equity, max open positions (starts at **1**), max trades per day, max spread gate, news blackout windows, minimum stop distance vs spread.
- Duplicate-signal prevention via deterministic signal_id + persistent registry.
- Emergency shutdown: kill-switch file + config flag + daily-loss breach all stop new orders immediately; a separate, explicit command is required to resume (never auto-resume after a risk halt).
- Demo-first: the bot refuses to run against a live account until a config flag is deliberately changed after demo validation gates pass. Account type (demo/live) is read from `account_info` and checked at startup, not trusted from config.

## 6. Technical decisions and why

| Decision | Alternative rejected | Reason |
|---|---|---|
| Modular monolith, one Windows process | Microservices | One instrument/account/machine; fewer failure modes |
| BrokerGateway interface + SimGateway | Direct MT5 calls in strategy code | Identical logic in backtest and live; testable without a terminal |
| Polling loop | Push callbacks | Python package has no OnTick callback; polling is the supported model |
| SQLite + Parquet/DuckDB | Postgres server | Single machine; zero admin; Parquet is ideal for tick/bar analytics; migrate later only if needed |
| UTC epoch ms everywhere + raw server time stored | Broker server time / local time | Server timezone/DST is a classic backtest-corruption source; raw value kept for audit |
| Server-side SL/TP on every order | Bot-managed exits only | Protection survives PC sleep, crash, internet loss |
| Deterministic signal_id + registry | In-memory "already traded" flag | Restart/crash cannot double-fire a signal |
| RiskManager veto + approval token | Risk checks inside strategy | Strategy bugs cannot bypass risk |
| No strategy in Phase 2 | "Simple placeholder strategy" | A placeholder becomes the de-facto strategy and contaminates measurement; Phase 2 proves plumbing + measurement first |

## 7. What Phase 2 deliberately does not do

No live trading. No strategy implementation. No parameter optimisation. No assumption of Exness contract size, spread, commission, swap, or tick value — those are retrieved by the read-only probe (see MT5 integration plan) and every downstream calculation reads them from the stored spec snapshot.

## Sources

1. PyPI — metatrader5 package (Windows wheels only): https://pypi.org/project/metatrader5/5.0.5370/ (accessed 2026-12-27)
2. MQL5 Reference — Python integration, `symbol_info`: https://www.mql5.com/en/docs/python_metatrader5/mt5symbolinfo_py (accessed 2026-12-27)
3. MQL5 Python function list (`initialize`, `copy_rates_*`, `copy_ticks_*`, `order_send`, `symbol_info_tick`): https://www.mql5.com/en/forum/393357/page37 (accessed 2026-12-27)
4. Exness — account types / lot limits / spread variability (official; specs still to be retrieved from terminal): https://www.exness.com/standard-accounts/ and https://www.exness.com/pro-accounts/ (accessed 2026-12-27)
5. Phase 1 research: `~/workspace/xauusd-phase1-research/10_Phase_1_Final_Report.md`
