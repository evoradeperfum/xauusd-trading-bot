# 09 — Failure Handling

Dashboard always shows the six states separately (doc 01) with ages, so
"what exactly is down" is visible instead of one generic indicator.

| Failure | Engine behaviour | Dashboard shows |
|---|---|---|
| Vercel unavailable | unaffected; keeps monitoring locally, buffers events | (unreachable) engine state preserved on return |
| Backend/gateway unavailable | outbound reconnect, bounded backoff; no new commands accepted; stale commands rejected on reconnect | backend offline; last known engine state + age |
| Windows VPS offline | — | engine offline after 3 missed heartbeats; last snapshot labelled stale |
| MT5 terminal disconnected | fail closed, bounded re-init attempts, report state | MT5 disconnected; account data stale-labelled |
| Broker connection lost | same as above; never fabricate prices | market data unavailable + last tick age |
| WebSocket disconnected | reconnect + re-auth + state resync (snapshot on connect) | live badge off until resynced |
| Invalid credentials | reject, wipe plaintext, report generic reason (no oracle detail) | connection failed; re-enter credentials |
| Account mode mismatch (profile Demo, account Real or vice versa) | reject connection, audit event | mismatch error naming expected vs actual classification |
| Missing XAUUSD symbol | report XAU/GOLD candidates, no substitution (existing rule) | symbol missing + candidates; owner must choose |
| Stale market data | mark stale by broker timestamp age; risk layer would veto | stale badge + age; spread from last real tick only |
| Invalid configuration | engine rejects, keeps previous active config, reports reason | config not applied + engine reason |
| Unauthorized command | reject + audit + alert; signature/scope failure | (not shown as success under any path) |
| Repeated command delivery | idempotent: return original result, execute once | single command record with final status |

Fail-safe default everywhere: when in doubt, do nothing, report exactly
why, and require a human decision.
