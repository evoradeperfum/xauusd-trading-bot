# 10 — Deployment Guide (Stage 9 executes this)

## Vercel (dashboard)
- Next.js app from `dashboard/`; environment variables for DB URL, auth
  secret, realtime gateway keys — never broker credentials.
- Managed PostgreSQL (Neon/Supabase) with backups; migrations run in CI.
- Custom domain + HTTPS; preview deployments must not point at production
  engines (separate env + pairing).

## Realtime gateway
- Managed (Ably/Pusher/Supabase Realtime) or small always-on service
  (Fly.io/Railway/VPS) terminating engine WSS + dashboard subscriptions.
- Holds control-plane signing key in its secret store; key rotation
  procedure documented before production use.

## Windows VPS (engine)
- Windows Server/11 VPS near broker for latency; MT5 terminal installed;
  Python 3.11+; repo cloned; `requirements-windows.txt`.
- Engine runs as a service/scheduled task, auto-start, auto-restart,
  outbound-only firewall (no inbound ports opened).
- DPAPI-protected keys/secrets; dedicated Windows user; updates policy.
- First run: pairing code from dashboard, verify key fingerprint,
  run read-only probe, confirm demo classification before anything else.

## Environments
Local dev (mock engine + local Postgres), staging (demo account only),
production. Real-account read-only only after Stage 10 security audit.
