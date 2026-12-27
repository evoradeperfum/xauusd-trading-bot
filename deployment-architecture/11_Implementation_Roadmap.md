# 11 — Implementation Roadmap

Each stage: tasks / files / dependencies / acceptance / tests. No stage
starts without approval of the previous. Trading permission and strategy
remain outside this roadmap (separate phases).

## Stage 1 — Architecture & security design ✅ (this directory)
Acceptance: docs 01–11 + README updated; conflicts and decisions listed.

## Stage 2 — Dashboard foundation, auth, database ✅ (implemented 2026-12-27; Neon/Better Auth/Drizzle/Tailwind; Ably deferred to Stage 4)
Tasks: Next.js app, auth (register/login/reset/sessions), Postgres schema
+ migrations, owner-scoped API skeleton, responsive shell pages.
Files: `dashboard/**`, migrations. Deps: D-DEP-1/2/3 decisions.
Acceptance: user can register/login; no engine features yet.
Tests: auth flows, session expiry, CSRF, owner-scoping, rate limits.

## Stage 3 — Windows engine remote-agent ✅ (implemented 2026-12-27; docs 12–13; Ably live connection pending Stage 4 token issuer)
Tasks: `remote_agent` module — pairing, DPAPI key storage, outbound WSS,
heartbeat, event reporting, command verifier (no-op actions first).
Files: `src/xauusd_bot/remote_agent/**`, tests with mock gateway.
Acceptance: engine pairs, heartbeats, shows online/offline correctly.
Tests: reconnect backoff, signature/expiry/nonce/idempotency rejection.

## Stage 4 — Secure dashboard↔engine communication
Tasks: realtime gateway integration, signed commands, ack/result,
audit log, live status in dashboard.
Acceptance: command round-trip with full audit; duplicates execute once.
Tests: replay, stale command, unauthorized user, offline queue expiry.

## Stage 5 — Account profiles & credential flow
Tasks: profiles CRUD, browser encryption, ciphertext relay, engine
decrypt + MT5 connect, demo validation, real read-only flag + confirm.
Acceptance: demo account connects from dashboard; real rejected by
default; no plaintext anywhere (verified by tests/log scans).
Tests: mode mismatch, invalid credentials, rotation, disconnect wipes.

## Stage 6 — Live account & market monitoring
Tasks: account snapshots, tick streaming (throttled), spec display,
staleness labelling, six-state status strip.
Acceptance: real broker bid/ask/spread + balances, stale clearly marked.
Tests: stale detection, throttle, masked login everywhere.

## Stage 7 — Bot controls (safe monitoring mode)
Tasks: start/stop/pause/resume monitoring, config update with engine
validation + ack. Acceptance: controls affect monitoring only; no trade
path exists. Tests: invalid config rejected, previous config retained.

## Stage 8 — Logs, reports, audit history
Tasks: log/event viewer, command history, snapshot history/reports,
retention policy. Tests: redaction, pagination, owner scoping.

## Stage 9 — Deployment
Tasks: Vercel + Postgres + gateway production setup, Windows VPS setup,
pairing, probe validation on demo. Acceptance: doc 10 checklist green.

## Stage 10 — E2E testing & security audit
Tasks: full-flow E2E (demo), threat-model verification (doc 08),
secret-scan of logs/DB, dependency audit, failure drills (doc 09).
Acceptance: audit report; only then consider real read-only enablement.

## Unresolved decisions
- D-DEP-1 Realtime gateway vendor vs self-hosted; Postgres vendor.
- D-DEP-2 ORM (Drizzle vs Prisma). D-DEP-3 Auth (Auth.js vs managed).
- D-DEP-4 VPS provider/location/budget. D-DEP-5 Dashboard domain.
- Carried over: D2 risk values, D4 alerts, D5 calendar, D6 session EA,
  D7 backups; Step 2 Windows probe still pending validation.
