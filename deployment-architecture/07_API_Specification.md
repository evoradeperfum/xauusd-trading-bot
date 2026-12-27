# 07 — API Specification (summary; OpenAPI in Stage 2)

All endpoints HTTPS, authenticated session cookie, CSRF token on
mutations, rate-limited, owner-scoped. Errors: `{error: {code, message}}`
with no secret material.

## Auth
- `POST /api/auth/register|login|logout`, `POST /api/auth/password-reset`

## Engines
- `POST /api/engines` create + pairing code (shown once)
- `GET /api/engines`, `GET /api/engines/:id` (six-state status)
- `POST /api/engines/pair` (agent, pairing code → credentials + keys)
- `DELETE /api/engines/:id` revoke (engine credential invalidated)

## Account profiles
- `POST/GET/PATCH/DELETE /api/account-profiles`
- `POST /api/account-profiles/:id/credentials` ciphertext envelope only
- `POST /api/account-profiles/:id/connect|disconnect` → signed command

## Bot control & config
- `POST /api/engines/:id/commands` `{action, params}` → command record
  (start/stop/pause/resume monitoring; config.update)
- `GET /api/commands/:id`, `GET /api/engines/:id/commands`

## Monitoring & history
- `GET /api/engines/:id/status|account|market|logs|reports`
- WSS subscribe: `engine:{id}` channel for heartbeat/tick/status events
  (short-lived subscribe token minted by API after auth check)

## Agent-facing (gateway, not Vercel functions)
- WSS connect with signed token; message types per doc 04.
