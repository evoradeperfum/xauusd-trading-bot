# 12 — Remote Agent Implementation (Stage 3, 2026-12-27)

Implemented in `src/xauusd_bot/remote_agent/`: `config`, `identity`
(stable UUID + fingerprint), `keystore` (separate X25519/Ed25519,
DPAPI on Windows, honest 0600 dev fallback elsewhere, rotation,
revocation), `pairing` (one-time, expiring, hashed, single-use,
audited), `transport` (abstraction, MockTransport, Ably adapter with
token-callback auth and engine-scoped channels, bounded backoff),
`heartbeat` (10s default, missed detection, six separate states),
`commands` (Ed25519 verification, expiry window, nonce replay +
command-id idempotency persisted in SQLite, allowlist only),
`agent` (lifecycle, safe command processing, status via existing
BrokerGateway), `windows_service` (pywin32, optional) + install/remove
PowerShell scripts (auto-start, restart recovery, no runtime admin).

Allowed commands: PING, GET_ENGINE_STATUS, GET_MT5_STATUS,
GET_ACCOUNT_STATUS, REQUEST_SHUTDOWN. Everything else — including
correctly signed BUY/PLACE_ORDER/ENABLE_TRADING — is rejected with
`unauthorized_command_type`. No broker passwords accepted over
transport; demo-only validation unchanged; real read-only flag is
engine-local and default false.

**Actual connection status: not connected.** No Ably token issuer or
credentials exist (Stage 4); the adapter refuses rather than
fabricating success. Mocked tests do not verify real connectivity.
Windows MT5 probe still pending; Step 2 not validated.
