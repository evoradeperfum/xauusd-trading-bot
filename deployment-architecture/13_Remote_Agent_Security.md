# 13 — Remote Agent Security Audit (Stage 3)

Reviewed: private-key protection (DPAPI current-user scope on Windows;
dev fallback is 0600 file and labelled as such — never use it for real
accounts), key separation (X25519 ≠ Ed25519, enforced by construction),
credential exposure (no broker passwords in agent/transport/logs;
logins masked), command replay (nonce + command-id SQLite persistence
across restarts), unauthorized registration (pairing code hashed,
expiring, single-use, audited; no hardcoded secrets), transport auth
(short-lived restricted Ably tokens from backend issuer; root key
never in agent; engine-scoped channels), message validation (schema,
engine ID, expiry window, signature, allowlist — fail closed when no
trust anchor configured), log sanitization (structured logs carry
codes/types only), local persistence (keys protected, command store
contains IDs/nonces only), service permissions (install needs admin
once; runtime standard account, outbound-only firewall).

## Unresolved risks / dependencies
- Backend token issuer + pairing endpoints do not exist yet (Stage 4);
  pairing is implemented agent-side and unit-tested, not end-to-end.
- DPAPI path untested on real Windows (mocked/fallback tested here).
- Compromised VPS can misuse DPAPI secrets as the service user —
  residual risk documented in doc 08.
- Ably SDK behaviour with real tokens unverified until Stage 4.
- Control-plane signing key custody/rotation is a Stage 4 backend duty.
