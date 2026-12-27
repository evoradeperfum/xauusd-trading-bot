# Technical Specifications

**Date:** 2026-12-27 · **Status:** Architecture validated; implementation not started. Read-only MT5 integration first; no order-execution implementation in this phase; no strategy.
This document closes audit gaps G1–G11, G15–G16 (see `07_Architecture_Audit_Report.md`). It specifies interfaces and rules; it is not code.

## 1. Application entry point and lifecycle

Single entry point: `python -m xauusd_bot <command> [--config PATH]`

| Command | Purpose | Writes orders? |
|---|---|---|
| `probe` | Read-only MT5 spec/account/history dump to JSON | Never |
| `collect` | Historical backfill + live tick/bar capture | Never |
| `measure` | Measurement reports from stored data | Never |
| `backtest` | Replay via SimGateway | Never (simulated) |
| `run --mode readonly` | Live loop, signals/risk evaluated, execution disabled | Never |
| `run --mode demo` | Future, separate approval | Demo only |
| `status` / `stop` | Heartbeat/state inspection; graceful shutdown / kill switch | Never |

Lifecycle: load+validate config → initialise logging → connect gateway (read-only checks, doc 02 §2) → reconcile state → main loop (poll cadence from config) → graceful shutdown on SIGINT/`stop` file (finish current cycle, flush storage, disconnect). A watchdog heartbeat file is touched every cycle; staleness = unhealthy.

## 2. Configuration management

- Format: TOML file + environment overrides. Precedence: CLI flag > environment > config file > built-in default. Secrets (if ever needed) only via environment; account password is never stored — terminal login is manual.
- Validated at startup with a typed schema (pydantic); unknown keys are an error, not ignored. Invalid config = refuse to start, with the offending key named.
- Sections: `account` (expected login, demo/live expectation), `symbol` (name or discovery pattern), `data` (paths, timeframes, poll cadence), `risk` (every limit in doc 04 §4 as a named value), `sessions` (approved UTC windows), `logging` (level, rotation), `alerts` (channel, decision D4).
- The effective config (secrets redacted) is written to the audit log at every startup. Risk-limit changes require restart and are audit-logged; there is no runtime limit editing.

## 3. BrokerGateway interface

All broker access goes through this interface. Only `MT5Gateway` imports `MetaTrader5`. All methods return typed dataclasses or raise a `GatewayError` subclass — never `None`-as-error, never raw MT5 tuples outside the adapter.

```python
class BrokerGateway(Protocol):
    def connect(self) -> TerminalState: ...
    def disconnect(self) -> None: ...
    def account(self) -> AccountState: ...            # balance, equity, margin, free margin, currency, leverage, is_demo
    def discover_symbols(self, pattern: str) -> list[SymbolRef]: ...
    def symbol_spec(self, symbol: str) -> SymbolSpec: ...   # full retrieved spec, validated (§4.3)
    def tick(self, symbol: str) -> Tick: ...           # bid, ask, server time, received UTC
    def bars(self, symbol: str, timeframe: Timeframe, start_utc, end_utc) -> list[Bar]: ...
    def ticks(self, symbol: str, start_utc, end_utc) -> list[Tick]: ...
    def positions(self) -> list[Position]: ...         # read-only in this phase
    def history_deals(self, start_utc, end_utc) -> list[Deal]: ...
    # Write methods exist in the interface but raise NotImplementedError
    # until the demo step is separately approved:
    def place_order(self, intent: OrderIntent) -> OrderResult: ...
    def modify_position(self, ticket: int, sl: float, tp: float) -> OrderResult: ...
    def close_position(self, ticket: int) -> OrderResult: ...
```

Error taxonomy: `NotConnected`, `WrongAccount`, `SymbolNotFound`, `SpecInvalid`, `StaleData`, `BrokerRejected(retcode)`, `AmbiguousResult` (send outcome unknown — reconcile, never blind-retry), `MarketClosed`. Every error carries the MT5 `last_error` code/message where applicable and is audit-logged.

**MT5 adapter:** wraps `initialize`, `terminal_info`, `account_info`, `symbols_get`, `symbol_select`, `symbol_info`, `symbol_info_tick`, `copy_rates_range`, `copy_ticks_range`, `positions_get`, `history_deals_get` (doc 02 §4). Single-threaded use from the main loop only.
**Simulation adapter:** same interface over stored Parquet data; fills at bid/ask with the measured cost model (spread from data where available, slippage model, commission/swap from retrieved specs). Deterministic: same inputs + seed ⇒ identical outputs.

## 4. MT5 / Exness integration specification (read-only first)

### 4.1 Initialisation and connection handling
`initialize(path)` → verify `terminal_info` connected + trade-allowed flags → verify `account_info` login matches config and demo/live expectation → select symbol → retrieve+validate spec → fresh-tick check. Any failure: refuse to proceed, log, alert. Reconnection: exponential backoff, full re-verification and reconciliation before resuming; no new signals processed while disconnected.

### 4.2 Symbol discovery
`symbols_get()` filtered by pattern (default `*XAUUSD*`); candidates reported with description/path; the configured exact name must match one candidate or startup fails listing candidates. This handles suffix variants across account types without guessing. The resolved name is audit-logged and stored with every dataset.

### 4.3 Contract specification retrieval and validation
Retrieved via `symbol_info` and stored as a timestamped snapshot: contract size, volume min/max/step/limit, tick size, tick value (profit/loss), digits, point, spread + spread_float, stops/freeze levels, filling/execution modes, swap mode/long/short/rollover day, margin initial/maintenance/hedged, currencies, trade mode. **No value is hardcoded anywhere; sizing and cost code read only the snapshot.**

Validation (any failure ⇒ `SpecInvalid`, refuse): contract size > 0; tick size > 0; tick value > 0; 0 < volume_min ≤ volume_max; volume_step > 0 and divides volume_min within tolerance; digits ≥ 0; point > 0; ask ≥ bid > 0 on the validation tick. Cross-checks: `order_calc_profit`/`order_calc_margin` for a hypothetical minimum-volume trade must agree with tick-value math within tolerance (calculation only, no order).

### 4.4 Trading sessions — known limitation and design
The Python package does not expose quote/trade session windows (audit C3). Design: (a) `trade_mode` from spec; (b) learned activity calendar from observed ticks/bars per weekday (UTC); (c) maintained holiday list; (d) approved trading windows in config (UTC, DST-aware for London/New York). Risk engine fails closed when session state is uncertain. Optional future MQL5 helper EA = decision D6, not a dependency.

### 4.5 Spread and execution information
Live spread from tick bid/ask every cycle; spread distribution by session/hour measured from collected ticks (doc 03 §5). Execution mode, filling mode, stops/freeze levels from spec snapshot; deviation policy defined now, used only when execution is approved.

## 5. Market data and historical data services

- **MarketDataService:** polls ticks at config cadence (default 500 ms; finalised after probe measures quote-update rate), detects closed bars, emits normalised `Tick`/`Bar` (UTC epoch ms + raw server time + offset). Stale tick (age > config threshold) ⇒ `StaleData`, signals suspended.
- **Server-offset algorithm:** offset = median over a rolling window of (tick server time − local UTC receipt time), re-estimated continuously; step changes (DST) detected and logged as events; records keep raw server time so conversion is always auditable/reversible.
- **HistoricalDataService:** chunked backfill (`copy_rates_range`, `copy_ticks_range`), resume-safe (watermark per symbol/timeframe in SQLite), then validation pipeline (doc 03 §3: schema, monotonicity, duplicates on primary key, gap detection vs learned calendar, outlier quarantine, cross-timeframe consistency) before Parquet write. Integrity: per-file row counts + checksums recorded in SQLite metadata; periodic re-validation job reports gap/duplicate/quarantine rates. Missing data is reported, never fabricated.

## 6. Strategy interface (no strategy in this phase)

```python
class Strategy(Protocol):
    name: str; version: str
    warmup_bars: dict[Timeframe, int]
    def evaluate(self, ctx: StrategyContext) -> Signal | None: ...
```

`StrategyContext` contains only closed bars up to the current bar, analysis outputs, and account/position state — future bars are structurally absent (no-lookahead by construction). Strategies are deterministic pure functions: no wall-clock, no I/O, no hidden state. `signal_id = hash(strategy name+version, symbol, timeframe, bar UTC time, direction)`; registry in SQLite prevents duplicate firing across restarts.

## 7. Independent risk engine — mandatory pre-trade checks

Evaluated in order; first failure rejects with a stable code; every decision (approve/reject + code + inputs) is audit-logged. The engine receives no previous-outcome input for sizing (no martingale/grid/loss-based increases — unrepresentable, doc 04 §2).

| Code | Check |
|---|---|
| R-01 | Kill switch / halt state inactive |
| R-02 | Connection healthy, tick fresh, spec snapshot valid and current |
| R-03 | Signal not duplicate (registry), not expired |
| R-04 | Open positions < max (incl. manual/unknown positions) |
| R-05 | Trades today < max; consecutive-loss halt not triggered |
| R-06 | Daily loss < limit; weekly loss < limit; drawdown from peak < limit |
| R-07 | Current spread ≤ session spread limit (measured percentile) |
| R-08 | Stop-loss present, correct side, distance ≥ max(stops level, spread multiple) |
| R-09 | Planned R:R ≥ 1:2 |
| R-10 | Position size from equity × risk% ÷ stop distance (retrieved tick size/value), rounded down to volume step, ≥ volume_min else reject |
| R-11 | Margin required (broker calculation) leaves configured free-margin buffer |
| R-12 | Within approved trading session (UTC); not in news blackout window (calendar source = D5) |
| R-13 | Resulting exposure (ounces, currency per $1 move) within configured cap |

Approval produces an `OrderIntent` with an approval token; the execution service accepts nothing else.

## 8. Execution service (specified, not implemented this phase)

Order lifecycle state machine: `INTENT → CHECKED (order_check) → SENT → CONFIRMED | REJECTED | AMBIGUOUS → RECONCILED`. `AMBIGUOUS` forces reconciliation against positions/history before any further action; blind retry is forbidden. Every order (future) carries server-side SL/TP, magic number, and signal_id in comment. In this phase the service exists only as this specification plus interface stubs raising `NotImplementedError`.

## 9. Logging and monitoring

- Structured JSON log lines: `ts_utc, level, module, event, signal_id?, ticket?, payload`. Levels: DEBUG/INFO/WARN/ERROR/CRITICAL. Rotating files with size+age caps; audit events additionally written to SQLite append-only table.
- Monitored signals: heartbeat age, connection state, tick age, spread, equity/drawdown, risk-halt state, data-quality rates, spec-change events. Alerts on: disconnect, stale data, risk halt, spec change, ambiguous result, data-quality breach. Channel = decision D4 (log-only until chosen).

## 10. Dependencies and testing

Minimal dependencies: `MetaTrader5` (Windows), `pandas`/`numpy`, `pyarrow` (Parquet), `duckdb` (analytics queries), `pydantic` (config). Versions pinned in `requirements.txt`/`pyproject.toml`; no other runtime dependencies without justification. Testing: unit tests for validation, sizing math, risk checks (each R-code), offset estimation, gap/duplicate detection; SimGateway determinism test; no-lookahead test (strategy context contains no future bars); config rejection tests. Tests run without a terminal (gateway faked) except a marked Windows-only integration test for the probe.
