# 02 — Dashboard Architecture (Vercel)

Stack: Next.js (App Router) + TypeScript, responsive UI (desktop/mobile),
PostgreSQL via an ORM/query layer (Drizzle or Prisma — D-DEP-2), secure
auth (Auth.js with database sessions, or a managed provider — D-DEP-3),
realtime subscription client for live updates. Proposed location in repo:
`dashboard/` (separate package; engine stays Python-only and independent).

## Pages

- **Auth:** register, login, password reset, session expiry, optional 2FA
  later. HttpOnly secure cookies, CSRF protection on mutations, rate limits.
- **Main dashboard:** six-state status strip (doc 01), account type
  (Demo/Real badge), broker server, masked login, balance/equity/margin/
  free margin/margin level, XAUUSD bid/ask/spread, last heartbeat age,
  bot status. Prices come only from engine events; stale data is labelled
  stale with its timestamp — never fabricated or silently frozen.
- **Account management:** multiple profiles, Demo/Real label, broker
  server + login, credential submission via browser-side encryption to the
  engine public key (doc 05), connect/disconnect, validation result.
  Passwords are never displayed, stored in browser storage, or logged.
- **Bot control:** start/stop/pause/resume in **safe monitoring mode**
  (controls the monitoring loop only; cannot initiate trades). Every
  command shows ID, status (queued → acknowledged → executed/failed),
  and audit entry.
- **Market monitoring:** bid/ask/spread, last update, data age, connection
  quality (heartbeat RTT/age), market-data availability.
- **Logs:** connection/account/engine events, errors, warnings, risk
  rejections, command history. Server-side redaction; no secrets ever.
- **Settings:** selected account/symbol, engine preferences, approved risk
  settings, dashboard preferences. Changes are *proposed* by the dashboard
  and become active only after engine validation + acknowledgement.

## Rules

- Dashboard never talks to MT5 and never holds broker plaintext.
- All authorisation is enforced server-side (owner-only per engine);
  client-side hiding is cosmetic only.
- Real-account UI is visually distinct (persistent REAL badge + confirm
  dialogs) to prevent demo/real confusion.
