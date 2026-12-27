# Architecture Audit Report

**Date:** 2026-12-27 · **Scope:** Phase 1 conclusions + Phase 2 documents 01–06 in this repository.
**Outcome:** Architecture is sound and preserved. Gaps were specification-level, not structural; they are closed by documents 08–10 added in this audit pass. No live trading, no strategy, no order-execution implementation.

## 1. Established decisions — preserved unchanged

| Decision | Where | Audit verdict |
|---|---|---|
| Modular monolith, one Windows process | 01 §2 | Correct for one instrument/account/machine |
| BrokerGateway with MT5 + Sim adapters; identical logic live/backtest | 01 §2 | Strongest anti-self-deception feature; keep |
| RiskManager independent veto; martingale/grid unrepresentable | 01 §3, 04 §2 | Keep; formalised as check list in 08 §7 |
| SQLite operational + Parquet market data | 03 §4 | Appropriate; no server dependency |
| UTC epoch ms + raw server time; measured server offset | 03 §2 | Correct; offset algorithm specified in 08 §5 |
| Server-side SL/TP on every order (future execution) | 02 §5, 04 §1 | Keep |
| Deterministic signal_id + persistent registry | 01 §3 | Keep; hash inputs fixed in 08 §6 |
| Broker specs retrieved, never hardcoded/assumed | 02 §1, §3 | Keep; validation rules in 08 §4 |
| Demo-first, live refused until gates pass | 04 §6 | Keep |
| 85%/1:2 = measured target, not design assumption | Phase 1 doc 10 §5 | Preserved verbatim in README + 10 checklist |

## 2. Missing specifications found — and where they are now defined

| # | Gap in docs 01–06 | Closed in |
|---|---|---|
| G1 | No application entry point / CLI command set / process lifecycle | 08 §1 |
| G2 | Configuration mentioned (pydantic, env) but no schema, precedence, or validation rules | 08 §2 |
| G3 | BrokerGateway named but no method signatures, return types, or error taxonomy | 08 §3 |
| G4 | Symbol discovery not specified (exact name/suffix unknown; variants like cent-account symbols) | 08 §4.2 |
| G5 | Spec validation rules absent (what values are rejected as impossible) | 08 §4.3 |
| G6 | Trading-session retrieval assumed possible — **it is not, via the Python package** (see §3, C3) | 08 §4.4 |
| G7 | Server-offset measurement described but no algorithm/robustness rules | 08 §5 |
| G8 | Strategy interface lacked context definition, warm-up, and no-lookahead enforcement | 08 §6 |
| G9 | Risk checks listed as limits, not as an ordered, individually testable check list with rejection codes | 08 §7 |
| G10 | Execution service described narratively; no state machine for order lifecycle (design only) | 08 §8 |
| G11 | Logging format named (JSON) but no event schema, levels, rotation, or alerting/monitoring spec | 08 §9 |
| G12 | Data-flow failure handling scattered across docs; no per-stage failure matrix | 09 |
| G13 | Roadmap stages (2.0–2.5) did not map to the 10-step implementation sequence | 06 (updated) + 10 |
| G14 | No completion criteria distinguishing "architecture complete" from "implementation complete" | 10 |
| G15 | Dependency list/version policy and testing strategy unspecified | 08 §10 |
| G16 | Economic-calendar source for news blackout unspecified | 08 §7 (decision D5) |

## 3. Contradictions / tensions found — resolutions

**C1. Execution described vs "no order execution in this phase."**
Docs 01/02/04 describe TradeExecutor behaviour in detail, while the governing rule for this phase forbids implementing order execution. **Resolution:** execution remains *specified* (08 §8 state machine) but is explicitly *not implemented* until the demo-trading step of the roadmap, behind its own approval. Read-only integration comes first; the gateway's write methods raise `NotImplementedError` in read-only mode by design.

**C2. Roadmap numbering vs implementation sequence.**
Doc 06 stages 2.1–2.5 bundle several of the 10 implementation steps and place "backtesting skeleton" before "demo plumbing", while the mandated sequence places strategy development (7) before backtesting (8) and demo (9). **Resolution:** doc 06 updated with an explicit mapping table; the 10-step sequence governs order of implementation; strategy development remains a separate approval gate (Phase 3) even though it appears as step 7 in the sequence.

**C3. Trading sessions cannot be retrieved from Python.**
MQL5 exposes `SymbolInfoSessionQuote/Trade`, but the official Python package does not expose session-window functions; `symbol_info().session_open/close` are prices, not times [1][2]. Docs 02/03 implied session times would come from the spec snapshot. **Resolution (08 §4.4):** sessions are *learned* from observed tick/bar activity + `trade_mode` + a maintained holiday calendar; an optional MQL5 helper EA is recorded as a future decision, not a dependency. Session restriction in the risk engine uses learned/approved UTC windows, never assumed broker hours.

**C4. "Awaiting approval" status lines.**
Docs 01–04 still say design is awaiting approval, yet Phase 2 continuation was authorised. **Resolution:** status lines updated to "architecture validated 2026-12-27; implementation not started; read-only first." Risk limit *values* remain proposals until the user approves them (decision D2) — that part was not silently upgraded.

**C5. Poll cadence vs tick completeness.**
Doc 01 suggests 250–1000 ms polling; doc 06 notes bursts can be missed. **Resolution:** cadence is a config value with a stated default and a measurement task (quote-update rate from the probe) before it is finalised (08 §5).

## 4. Missing components (still open — decisions, not oversights)

| # | Component / decision | Needed from | Blocks |
|---|---|---|---|
| D1 | Exness account type + exact symbol name + demo account existence | User | Probe (step 2) |
| D2 | Approval/adjustment of proposed risk limit values (04 §4) | User | Risk engine defaults (step 6) |
| D3 | Windows PC availability vs Windows VPS for collection/demo | User | Steps 3, 9 |
| D4 | Alerting channel (e.g. Telegram/email/none initially) | User | Monitoring spec finalisation |
| D5 | Economic calendar source for news blackout | User/research | Risk check R-11 activation |
| D6 | Whether an MQL5 helper EA is acceptable for session windows | User | Optional; learned-calendar fallback exists |
| D7 | Data backup destination | User | Step 4 hardening |

None of D1–D7 blocks completing the *architecture*; D1 blocks the first implementation step (read-only probe).

## 5. Technical risks (architecture-level)

1. **Windows-only, polling-only MT5 Python** — missed quote bursts; single point of failure (PC/terminal/internet). Mitigated by server-side SL/TP (future), watchdog, VPS option. Residual risk remains.
2. **Session-window blindness** (C3) — learned calendar can be wrong around holidays/DST; risk engine must fail closed (no trade) when session state is uncertain.
3. **Server-time offset estimation error** — corrupts UTC conversion, session logic, and backtests silently. Mitigated by continuous re-measurement + raw-time retention (08 §5).
4. **Broker condition changes** — spread/swap/margin/spec changes mid-operation; spec-snapshot diffing + pause-on-material-change (02 §5).
5. **Shallow tick history** — backtests may be bar-based with modelled costs; fill realism is bounded and must be labelled.
6. **Sim/live divergence** — SimGateway cost model fitted on demo fills; divergence monitored as a metric, not assumed away.
7. **Overfitting / multiple testing** in later strategy work — pre-registration + locked holdout (03 §6) are architectural requirements, not optional process.
8. **Target pressure** — the 85%/1:2 target must never leak into definitions or parameter choices (Phase 1 verdict preserved).

## Sources

1. MQL5 forum — Python API lacks SymbolInfoSessionQuote/Trade equivalents: https://www.mql5.com/en/forum/506998 (accessed 2026-12-27)
2. MQL5 Reference — `symbol_info` fields: https://www.mql5.com/en/docs/python_metatrader5/mt5symbolinfo_py (accessed 2026-12-27)
3. This repository: `phase1-research/10_Phase_1_Final_Report.md`, `phase2-architecture/01–06`
