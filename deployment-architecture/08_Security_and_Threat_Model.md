# 08 — Security & Threat Model

## Assets
Broker credentials (highest), engine private keys, dashboard accounts,
command integrity, account/market data, audit history.

## Threats and mitigations

| Threat | Mitigation |
|---|---|
| Dashboard account takeover | argon2id, rate limiting, session expiry/revocation, optional 2FA, audit + alerts on sensitive actions |
| Backend/DB breach | only ciphertext credentials stored; passwords hashed; engine keys never leave VPS; least-privilege DB access |
| Credential interception | browser→engine public-key encryption; HTTPS/WSS everywhere; no secrets in URLs/logs/storage |
| Malicious/rogue command | control-plane Ed25519 signature verified by engine; expiry + nonce replay cache; idempotency; engine-side schema + state + risk validation |
| Engine impersonation | pairing code single-use; signed WSS auth; key fingerprint verification; revocation |
| Replay / duplicate delivery | command_id idempotency, nonce cache, expiry; duplicates return original result |
| Demo/real confusion | persistent REAL badges, explicit confirmation, engine-side `allow_real_readonly` flag dashboard cannot set |
| XSS/CSRF | framework escaping, CSP, HttpOnly cookies, CSRF tokens, no credential in DOM after submit |
| VPS compromise | DPAPI + ACLs, no inbound ports, Windows updates, minimal software; residual risk accepted and documented — a compromised VPS can misuse stored secrets, so real-account use needs this understood |
| Insider/vendor access | managed services chosen with encryption at rest; ciphertext-only design limits exposure |
| DoS / spam commands | rate limits per user/engine, command queue bounds, tick throttling |

## Non-negotiables

- A dashboard command can never bypass risk-engine restrictions or enable
  trading permission; both are engine-local, separately approved.
- No order-placement command type exists until the trading phase.
- Secrets never appear in logs, events, audit, analytics, or error text;
  automated redaction tests are part of Stage 10.
