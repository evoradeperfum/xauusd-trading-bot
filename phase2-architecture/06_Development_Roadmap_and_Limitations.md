# Development Roadmap + Technical Limitations

**Date:** 2026-12-27 · **Status:** Architecture validated (audit doc 07). Each implementation step starts only after approval of the previous step's output.

## Roadmap

### Implementation sequence (governing order) and stage mapping

| Step | Implementation step | Maps to stage below |
|---:|---|---|
| 1 | Project foundation | 2.1 (with probe) |
| 2 | MT5 read-only connection (probe) | 2.1 |
| 3 | Historical data collector | 2.2 |
| 4 | Data validation and storage (+ measurement report) | 2.2–2.3 |
| 5 | Simulation broker | 2.4 |
| 6 | Risk engine | 2.5 (before any demo order) |
| 7 | Strategy development | Phase 3 gate — separate approval |
| 8 | Backtesting | Phase 3, using 2.4 machinery |
| 9 | Demo trading | 2.5 |
| 10 | Live deployment readiness review | After demo gates (doc 04 §6) |


### Stage 2.0 — Architecture approval (this document set)
You review: architecture, MT5 plan, data/storage design, risk defaults, diagram, limitations, and answer the account questions (account type, demo availability, exact symbol name, PC/VPS).

### Stage 2.1 — Read-only probe (first code, runs on your Windows PC)
Script that connects to MT5, dumps terminal/account/symbol specs, tick sample, history depth per timeframe, server-time offset. **Places no orders.** Output JSON reviewed together; spec table filled with retrieved values.
*Gate:* real contract size/tick value/spread/swap known; symbol + account type confirmed.

### Stage 2.2 — Data collector
Backfill bars (M1–D1) and available ticks; live tick/bar capture; validation pipeline; Parquet + SQLite storage; data-quality report (gaps, duplicates, quarantine).
*Gate:* e.g. ≥ 2 weeks of clean live capture plus maximum available history backfilled, quality report reviewed.

### Stage 2.3 — Measurement report
ATR/volatility by session, spread distributions, cost-per-trade in R terms, regime statistics — all from your Exness feed. This replaces every number Phase 1 refused to invent.
*Gate:* you review measured costs/volatility; session/spread-gate settings decided from data.

### Stage 2.4 — Backtesting engine skeleton
Event-driven replay, SimGateway with measured cost model, walk-forward/holdout machinery, metrics + confidence intervals, no-lookahead and reproducibility tests. Validated with a trivial non-strategy (e.g. scheduled dummy signals) purely to prove accounting correctness — **not** a trading strategy.
*Gate:* accounting reconciles to the cent on synthetic cases; cost model sanity-checked.

### Stage 2.5 — Demo execution plumbing
RiskManager, TradeExecutor, PositionManager, kill switches, reconciliation, audit logging — exercised on an Exness **demo** account with manually triggered test signals (not a strategy) to measure real fill/slippage behaviour and prove safety limits fire correctly.
*Gate:* zero duplicate/orphan orders; limits demonstrably halt trading; restart recovery proven.

### Phase 3 (separate approval) — Strategy research
Only after 2.1–2.5: pre-registered hypotheses from the Phase 1 shortlist (trend/momentum, volatility sizing, mean reversion, event studies), tested out-of-sample with the machinery above. The 85% / 1:2 target is measured against, never engineered toward.

## Identified technical limitations

1. **Windows-only execution.** The official MetaTrader5 Python package ships Windows wheels only and needs a local terminal [1]. Live running means your PC staying on (sleep/power/internet risks) or a Windows VPS. This workspace cannot run the live bot.
2. **Polling, not push.** No OnTick callback into Python; tick capture is poll-based, so very fast quote bursts can be missed between polls. Poll cadence vs CPU/terminal load is a measured trade-off.
3. **Broker-limited tick history.** MT5 tick backfill depth depends on the broker server; expect shallow history. Deep tick backtests may need an independent data source (Phase 1, doc 08) with basis differences vs Exness prices.
4. **No true volume.** XAUUSD CFD tick volume = quote updates on your broker's feed. Volume-profile/order-flow remain invalid on this data (Phase 1).
5. **Broker conditions change.** Spread, swap, margin/leverage, and even symbol availability can change (news, rollover, account status). Spec snapshots + change detection mitigate, not eliminate.
6. **Backtest ≠ live.** Fills, slippage, spread widening, requotes/rejections, and latency differ; demo forward-testing is mandatory and still not identical to live.
7. **Single point of failure.** One PC, one terminal, one account, one internet connection. Server-side SL/TP bounds the damage; it does not make the system highly available.
8. **Server-time/DST complexity.** Broker server timezone must be measured and monitored; mistakes here silently corrupt session logic and backtests.
9. **Account-type dependence.** Commission/swap/symbol suffix differ across Standard/Pro/Raw Spread/Zero/Cent accounts; the design adapts via retrieved specs, but results on one account type do not transfer automatically to another.
10. **Regulatory/broker terms.** Automated trading must comply with Exness terms for your entity/country; leverage and product availability are jurisdiction-dependent. Verify before any live step.
11. **The 85% target.** Phase 1 verdict stands: 85% win rate at 1:2 is almost certainly unrealistic. The architecture is built to *measure* honestly — it cannot manufacture that edge, and no stage of this roadmap promises it.

## Sources

1. PyPI metatrader5 (Windows wheels): https://pypi.org/project/metatrader5/5.0.5370/ (accessed 2026-12-27)
2. MQL5 Reference, Python integration: https://www.mql5.com/en/docs/python_metatrader5/mt5symbolinfo_py (accessed 2026-12-27)
3. Phase 1: `~/workspace/xauusd-phase1-research/08_Historical_Data_Requirements.md`, `10_Phase_1_Final_Report.md`
