# Historical Data Collection Plan + Database/Storage Design

**Date:** 2026-12-27 · **Status:** Architecture validated 2026-12-27; implementation not started.

## 1. What we collect

| Dataset | Source | Purpose |
|---|---|---|
| Ticks (bid/ask) | Live polling + `copy_ticks_range` backfill where available | Spread/slippage measurement, realistic backtest fills |
| Bars M1, M5, M15, H1, H4, D1 | `copy_rates_range` backfill + live closed-bar capture | Analysis, backtests at multiple horizons |
| Symbol spec snapshots | `symbol_info` at every startup + daily | Detect broker spec/swap/margin changes; cost model inputs |
| Account snapshots | `account_info` each cycle (sampled to storage) | Equity curve, drawdown, margin monitoring |
| Orders/deals history | `history_deals_get` | Actual commission/swap/fill prices — ground truth for costs |
| Economic calendar events | Manual/imported schedule (CPI, NFP, FOMC, PCE…) | News blackout windows, event-impact measurement |

Higher timeframes are **derived from M1/ticks where possible** and cross-checked against broker-provided H1/H4/D1 bars; discrepancies are logged (they reveal timezone/session alignment). Broker bars are bid-based OHLC with tick-volume (quote-update count) — there is no true volume (Phase 1 conclusion), and tick volume is stored but never treated as traded volume.

## 2. Timezone handling (a first-order correctness issue)

- Every record stores: `ts_utc_ms` (epoch milliseconds, UTC), `ts_server_raw` (exactly as MT5 reported), and `server_offset_sec` (estimated broker offset at collection time).
- MT5 bar/tick times are broker server time presented as epoch-like values; the offset is **measured** by the probe and re-measured continuously (tick time vs local UTC), never assumed. DST transitions in server time are detected as offset changes and logged as events.
- All analysis, session definitions (Asian/London/New York), and backtests operate in UTC. Session boundaries are defined in UTC with explicit DST rules for London/New York local times.
- The PC clock must be NTP-synced; clock drift is monitored and logged.

## 3. Validation pipeline (nothing enters the store unchecked)

Every batch passes, in order:

1. **Schema/range:** prices > 0, ask ≥ bid, high ≥ max(open,close), low ≤ min(open,close), volume ≥ 0.
2. **Monotonicity:** timestamps strictly increasing within a series; duplicates detected on (symbol, timeframe, ts) primary key and rejected/quarantined, never silently overwritten.
3. **Gap detection:** expected bar grid per timeframe vs actual, excluding weekends and known market closures (learned trading-session calendar, updated from observed data + spec sessions). Gaps produce a data-quality report: count, location, duration. Missing bars are **never fabricated** — backtests must know data is missing, and strategies must handle gaps.
4. **Outlier screen:** bar range or tick jump beyond a robust threshold (e.g. > 10× rolling median range) is quarantined for review — bad ticks from the feed must not become fake signals or fake backtest profits.
5. **Spread sanity:** spread distribution tracked; zero/negative spread or extreme spread spikes flagged.
6. **Cross-timeframe consistency:** aggregated M1 → H1 compared with broker H1; mismatch rate reported.

Quarantined records go to a separate table/file with the rejection reason. Data-quality metrics (gap %, duplicate %, quarantine %) are part of every measurement/backtest report — a backtest on dirty data is labelled as such.

## 4. Storage design

**Parquet files for market data** (columnar, compressed, ideal for analytics; queried with DuckDB/pandas):

```
data/
  ticks/symbol=XAUUSD/date=2026-12-27/*.parquet
  bars/symbol=XAUUSD/timeframe=M1/year=2026/*.parquet
  bars/symbol=XAUUSD/timeframe=M5/...  (M15, H1, H4, D1)
  specs/symbol=XAUUSD/*.json            # timestamped spec snapshots
  quarantine/...
```

Tick schema: `ts_utc_ms, ts_server_raw, bid, ask, spread, flags`.
Bar schema: `ts_utc_ms, ts_server_raw, open, high, low, close, tick_volume, spread_points, real_volume`.

**SQLite for operational state** (single file, transactional, zero admin):

- `signals(signal_id PK, strategy_version, symbol, timeframe, bar_ts_utc, direction, entry_ref, sl, tp, status, created_utc)`
- `risk_decisions(id, signal_id, approved, reason, size_lots, risk_amount, equity_at_decision, ts_utc)`
- `orders(ticket PK, signal_id, magic, symbol, type, volume, price_req, price_fill, sl, tp, retcode, ts_utc)`
- `deals(deal_id PK, ticket, commission, swap, profit, price, ts_utc)` — from broker history
- `positions_snapshot(...)`, `account_snapshot(ts_utc, balance, equity, margin, free_margin)`
- `audit_log(id, ts_utc, module, event, payload_json)` — append-only
- `risk_state(day, starting_equity, peak_equity, realised_pnl, trades_today, halted, halt_reason)`
- `data_quality(run_id, dataset, gaps, duplicates, quarantined, checked_utc)`

Backups: nightly copy of SQLite + incremental Parquet sync to a second location (external drive/cloud folder of your choice). The research plane works on copies; the Windows execution plane is the only writer of operational state.

## 5. Market measurement tools (built on collected data, not articles)

Each tool is a pure function + a report; all numbers come from your Exness feed:

- **ATR / volatility:** ATR(14) per timeframe; realised volatility from M1 returns; volatility by hour-of-day and session (Asian/London/NY/overlap) — median and percentiles, not just means.
- **Session behaviour:** range, direction persistence, and spread by session; LBMA auction and COMEX open windows flagged.
- **Spread & costs:** spread distribution by hour/session/news proximity (median, p90, p99, max); commission per lot from actual deals; swap actually charged; total round-trip cost in R terms for typical stop distances.
- **Slippage:** requested vs filled price on demo orders; in backtests, a slippage model fitted to those observations (including news-window widening).
- **Trend/momentum:** return over fixed lookbacks, moving-average slope, ADX-style measures — distributions by regime, no strategy claims.
- **Regimes:** volatility terciles, trend/range classification by pre-registered rules; how often each occurs, how long they persist.
- **Risk exposure:** equity drawdown, margin utilisation, exposure in ounces and currency per $1 move.

Deliverable of this stage is a **measurement report on your actual feed** — the numbers Phase 1 explicitly refused to invent (ADR, session shares, typical spread) get measured here.

## 6. Backtesting requirements (engine design)

- Event-driven replay through the same modules as live (SimGateway fills at bid/ask with spread, slippage model, commission, swap from retrieved specs).
- Costs are mandatory: a run with zero costs is labelled invalid for decision-making.
- Splits: in-sample for development, out-of-sample for validation, **locked holdout** touched once; walk-forward windows as the default evaluation.
- Pre-registration: hypothesis, rules, parameters, and success criteria written before each test; every run logged (including failures) to prevent silent multiple-testing.
- Metrics: win rate (+Wilson CI), expectancy in R (+bootstrap CI), profit factor, max drawdown, average R, sample size, trades/month, cost drag. Prediction accuracy, setup accuracy, and trade win rate reported separately.
- The 85% / 1:2 target is reported against, never optimised toward by definition games. A result is interesting if expectancy after costs is positive out-of-sample with controlled drawdown — whatever the win rate is.
