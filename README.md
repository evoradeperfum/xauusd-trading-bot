# XAUUSD Trading Bot — Research & Architecture

Evidence-based research and system design for an automated XAUUSD (gold) trading system.

**Stack (planned):** Exness broker · MetaTrader 5 · Python · Windows 11

> **Status:** Phase 1 research complete; Phase 2 architecture complete and validated; **Implementation Step 1 (foundation) and Step 2 (read-only MT5 adapter + probe) complete in code** (2026-12-27), validated by mocked tests. The probe still needs its first run on the Windows PC against the Exness Standard Cent demo account to retrieve actual specifications. No strategy, no backtest results claimed, and no live or demo trading has been done from this repository. Educational material only — not financial advice. Leveraged CFD trading carries a high risk of loss.

## Contents

### Phase 1 — Market research (`phase1-research/`)
1. XAUUSD market fundamentals
2. Gold market sessions
3. Macroeconomic factors
4. Trading methodologies (12 methodologies assessed for evidence and testability)
5. Liquidity and market structure
6. Volume and order flow
7. Risk management
8. Historical data requirements
9. Research sources
10. Phase 1 final report

Key Phase 1 conclusions:
- Retail XAUUSD is a broker CFD with no true traded volume on MT5 (tick volume = quote updates).
- An 85% win rate at 1:2 risk-to-reward implies +1.55R expectancy per trade before costs and is almost certainly unrealistic as stated; it is treated only as a measured research target.
- SMC/ICT concepts had no credible peer-reviewed validation in the sources reviewed; trend/momentum, volatility, and mean reversion ranked highest for testability.

### Phase 2 — Bot architecture (`phase2-architecture/`)
1. Technical architecture (modular monolith, BrokerGateway with MT5/Sim implementations)
2. MT5 + Exness integration plan (read-only spec probe first; broker specs are retrieved, never assumed)
3. Historical data collection and storage design (Parquet + SQLite, UTC-first timestamps)
4. Risk management specification (independent veto layer; no martingale/grid by construction)
5. System component diagram (Markdown/Mermaid + SVG)
6. Development roadmap and technical limitations
7. Architecture audit report (gaps, contradictions, open decisions)
8. Technical specifications (entry point, config, interfaces, risk checks R-01…R-13)
9. Component interaction and failure handling
10. Phase 2 completion checklist

## Principles

- Capital preservation before return targets.
- No martingale, no grid recovery, no loss-based lot increases.
- Every important claim is sourced or labelled as a hypothesis.
- Results are never manipulated, overfitted, or selectively reported to meet an accuracy target.
- Demo/paper validation before any live capital.

## Implementation

Step 1 provides the foundational Python package: configuration
(TOML + environment overrides, pydantic-validated), structured JSON logging
with rotation, application lifecycle with heartbeat and graceful shutdown,
CLI structure, and foundational interfaces. Step 2 adds a strictly
read-only MT5 adapter and probe: it connects to the terminal, rejects any
account not confirmed as demo, discovers/validates the exact `XAUUSD`
symbol specifications retrieved from MT5 (never hardcoded), and writes a
structured JSON report with the account login masked. `ExecutionService`
remains disabled — every order-placement/modification method raises
`NotImplementedError`, and the read-only adapter exposes no order path.

Requires Python 3.11+.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/macOS: source .venv/bin/activate
pip install -r requirements-dev.txt
cp config.example.toml config.toml   # Windows: copy config.example.toml config.toml

python -m pytest                     # foundation tests (no MT5 needed)
python -m xauusd_bot --help          # if installed: xauusd-bot --help
python -m xauusd_bot --config config.toml status
python -m xauusd_bot --config config.toml run --duration-seconds 5
```

### Read-only MT5 probe (Windows, Step 2)

On the Windows PC: install MT5, log in manually to the Exness Standard
Cent **demo** account, then:

```powershell
pip install -r requirements-windows.txt
python -m xauusd_bot --config config.toml probe --output probe_report.json
```

The probe fails closed if the account is not demo or the exact `XAUUSD`
symbol/specifications do not validate (available XAU/GOLD symbols are
reported, never auto-substituted). Send `probe_report.json` back for review;
it contains no password and the login is masked.

Note: running from a source checkout without installing needs `src` on
`PYTHONPATH` (pytest is preconfigured for this in `pyproject.toml`), or
install the package with `pip install -e .`.

Environment overrides use `XAUUSD_BOT__<SECTION>__<KEY>`, e.g.
`XAUUSD_BOT__DATA__POLL_INTERVAL_MS=250`. Unknown keys and invalid values
are rejected at startup.

Later steps (each separately approved): MT5 read-only probe, data
collection, validation/storage, simulation broker, risk engine, strategy
(Phase 3 gate), backtesting, demo trading, live readiness review. See
`phase2-architecture/10_Phase2_Completion_Checklist.md`.

## Deployment architecture (Stage 1 design complete, 2026-12-27)

Three-component system — Stage 1 design approved; **Stage 2 dashboard
foundation implemented** in `dashboard/` (Next.js + TypeScript + Tailwind
+ Better Auth + Drizzle + Neon; auth, schema/migrations, responsive shell,
Not Connected / trading Disabled states; no Ably, no MT5, no broker
credentials). **Stage 3 remote agent implemented** (`src/xauusd_bot/remote_agent/`: identity, DPAPI keys, pairing, Ably transport adapter, heartbeat, signed safe commands; not connected to Ably yet — Stage 4 token issuer pending). Awaiting approval before Stage 4.

- **Dashboard (Vercel):** Next.js + TypeScript, auth, account profiles,
  bot controls (safe monitoring mode), live monitoring, logs/reports.
  Never talks to MT5; never stores plaintext broker passwords.
- **Control plane:** PostgreSQL + realtime WSS gateway (Vercel functions
  cannot host persistent WebSockets, so the gateway lives outside them).
  Signed, expiring, idempotent commands; full audit.
- **Trading engine (Windows VPS):** this Python project + a future
  remote-agent with outbound-only WSS (no inbound ports), DPAPI-protected
  keys, browser-encrypted credential decryption in-process, independent
  command validation. Engine runs independently of the browser session.

Demo connection + read-only inspection first; real-account connection is
read-only, gated by an engine-side flag the dashboard cannot set, and
trading permission remains disabled until a separate phase and explicit
approval. Full design, threat model, failure handling, and the 10-stage
roadmap: [`deployment-architecture/`](deployment-architecture/01_System_Architecture.md).
Step 2's Windows MT5 probe is still pending validation.

## Market data foundation

Historical pipeline implemented (mock-tested): chunked/incremental
bar+tick collection via the existing read-only gateway, measured
server-offset UTC normalization, validation/quality reports, SQLite
metadata + partitioned Parquet, causal feature engineering, session
analysis, chronological dataset splits. Docs: `market-data/`.
Actual Windows probe/collection still pending — no broker data claimed.

## Phase 3 strategy research

Research framework implemented (`src/xauusd_bot/research/`, docs in
`phase3/`): data validation gate, 4 causal strategies, MTF alignment,
event-driven backtester, metrics, walk-forward/sensitivity/baseline.
**Data gate currently FAILS (no genuine MT5 data yet)** — `backtest`
command stops with a validation report and produces no performance
numbers. Windows probe + collection required first.
