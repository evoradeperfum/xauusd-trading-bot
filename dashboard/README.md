# XAUUSD Dashboard (Stage 2)

Next.js (App Router) + TypeScript + Tailwind CSS + Better Auth + Drizzle
ORM + Neon PostgreSQL. Ably realtime is Stage 4 — not integrated yet.
Engine/MT5 show **Not Connected**; trading permission **Disabled**.
No fabricated balances, prices, or statistics anywhere.

## Local setup

1. Create a Neon project at https://neon.tech → copy the pooled
   connection string (`postgresql://…?sslmode=require`).
2. `cp .env.example .env.local` and fill in:
   - `DATABASE_URL` — Neon connection string (server-only)
   - `BETTER_AUTH_SECRET` — `openssl rand -base64 32`
   - `BETTER_AUTH_URL` — `http://localhost:3000` locally
3. Install and migrate:
   ```bash
   npm install
   npm run db:migrate     # applies drizzle/ migrations (never push/sync in prod)
   npm run dev
   ```
4. Open http://localhost:3000 → register → dashboard overview.

Password reset: no email provider is configured in Stage 2. In
development the reset link is logged to the server console; production
logs a warning and does not claim delivery. Configure a real provider
before relying on reset emails.

## Checks
```bash
npm run typecheck && npm run lint && npm test && npm run build
```
Database connectivity test runs only when `TEST_DATABASE_URL` is set.

## Vercel deployment (prepare only — not deployed in Stage 2)
1. Import the GitHub repo in Vercel; set **Root Directory** to `dashboard`.
2. Environment variables (Production): `DATABASE_URL` (Neon),
   `BETTER_AUTH_SECRET`, `BETTER_AUTH_URL` (your production URL).
   Never put secrets in `NEXT_PUBLIC_*`.
3. Apply migrations against Neon before first deploy:
   `DATABASE_URL=… npm run db:migrate`
4. Deploy via GitHub integration. The login/dashboard load without the
   Windows engine running.
