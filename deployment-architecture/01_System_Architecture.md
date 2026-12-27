# 01 — System Architecture (Stage 1 design, 2026-12-27)

Status: **design only**. Nothing in this directory is implemented yet.
Step 2 (read-only MT5 probe) is code-complete but **not validated** — the
Windows probe against the Exness Standard Cent demo has not been run.
No strategy, no order execution, no profitability claim.

## Current state (inspected at commit b83224a)

- Python modular monolith (`src/xauusd_bot/`): config (TOML+pydantic),
  JSON logging, lifecycle/heartbeat, CLI, domain types/errors.
- `ReadOnlyMT5Gateway`: lazy `MetaTrader5` import, bounded reconnect,
  demo-only fail-closed validation, exact-symbol discovery with XAU/GOLD
  candidates (no substitution), spec validation, masked-login probe report.
- Interfaces only: `BrokerGateway`, `MarketDataService`,
  `HistoricalDataService`, `Strategy`, `RiskManager`, `ExecutionService`.
  **Correction:** there is no simulation adapter implementation yet — only
  the `BrokerGateway` protocol a future `SimGateway` will satisfy.
- `DisabledExecutionService` raises `NotImplementedError`; the MT5 adapter
  write methods raise too. 44 mocked tests pass.

## Three components

```mermaid
flowchart LR
  subgraph Vercel
    UI[Next.js dashboard<br/>TypeScript, responsive]
    API[Next.js API routes<br/>auth, commands, queries]
  end
  subgraph ControlPlane[Control plane]
    PG[(PostgreSQL)]
    WS[Realtime gateway<br/>WSS, outside Vercel functions]
  end
  subgraph WindowsVPS[Windows VPS - no inbound ports]
    AGENT[Remote agent<br/>outbound WSS client]
    ENGINE[Existing Python engine<br/>modular monolith]
    MT5[MT5 terminal]
  end
  UI -->|HTTPS| API
  UI <-->|WSS subscribe| WS
  API --> PG
  API -->|signed commands| WS
  AGENT <-->|outbound WSS| WS
  AGENT --> ENGINE --> MT5
  MT5 -->|broker connection| EXNESS[Exness server]
```

Key platform fact: **Vercel serverless functions cannot host a persistent
WebSocket server.** Live updates therefore use a realtime gateway outside
Vercel functions (managed service such as Ably/Pusher/Supabase Realtime, or
a small always-on gateway on Fly.io/Railway/a VPS). The dashboard itself,
its API routes, and auth run on Vercel; PostgreSQL is managed (Neon or
Supabase Postgres). Final vendor choice is an unresolved decision (D-DEP-1).

## Responsibilities

| Component | Runs on | Owns | Never does |
|---|---|---|---|
| Dashboard | Vercel | auth UI, account profiles UI, controls, monitoring, reports, settings | talk to MT5; store plaintext broker passwords |
| Control plane | Vercel API + Postgres + realtime gateway | users, engines, commands, audit, event fan-out | decrypt broker credentials; place orders |
| Remote agent | Windows VPS | outbound WSS, heartbeat, command verification/execution, credential decryption | accept inbound connections; bypass engine validation |
| Trading engine | Windows VPS | MT5 read-only adapter, risk veto, (later) strategy/execution behind separate approvals | trust dashboard input without independent validation |

## State model (six separate states, never one "connected" light)

`dashboard_online`, `backend_online`, `engine_online` (heartbeat age),
`mt5_connected`, `account_validated` (demo/real classification + spec
validation), `trading_permission_enabled` (default **false**, separate
phase + explicit approval). Connection permission ≠ trading permission.

## Conflicts with Phase 1/2 decisions

1. **Demo-only validation vs real account profiles.** Existing code rejects
   non-demo accounts. Resolution: keep that default; real-account
   *read-only* connection becomes possible only via an explicit engine-side
   config flag + dashboard confirmation (doc 05). Trading permission stays
   disabled regardless. The existing behaviour is not silently changed.
2. **Manual terminal login vs dashboard credential submission.** Phase 2
   assumed no stored password. Resolution: browser-encrypted credentials,
   private key only on the engine, DPAPI at rest (doc 05). This is a new
   risk surface and is treated as such in doc 08.
3. **PC vs VPS (old D3).** This upgrade effectively decides: Windows VPS
   for the engine. Dashboard works from any browser; engine independence
   from the browser session is preserved.
4. No conflict with: modular monolith, ports/adapters, risk veto,
   no-martingale/grid by construction, no hardcoded specs, SQLite/Parquet
   engine-local storage (Postgres is dashboard/control-plane only),
   85%/1:2 as research targets only.
