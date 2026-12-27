# 05 — Account Authentication & Credential Security

## Principles

- Broker passwords: never plaintext in dashboard, backend, database,
  browser storage, URLs, logs, or analytics. The backend only ever relays
  and (briefly) stores **ciphertext** it cannot decrypt.
- Private key exists only on the authorised Windows engine, protected by
  Windows DPAPI (current-user scope) with restrictive ACLs.
- Connection permission ≠ trading permission. Trading permission default
  false; separate phase + explicit approval to change.

## Credential flow

1. Engine generates an X25519 keypair at pairing; public key registered
   with the control plane and shown (fingerprint) in the dashboard so the
   owner can verify it out-of-band.
2. Browser encrypts the password with an ephemeral keypair:
   X25519 ECDH → HKDF → AES-256-GCM (WebCrypto), or libsodium sealed box.
   Payload binds `engine_id`, `account_profile_id`, timestamp, nonce.
3. Backend stores ciphertext only until delivery/ack, then deletes it.
   It is never sent as an "ordinary command" parameter in plaintext.
4. Engine decrypts in-process, uses it for `mt5.initialize(login,
   password, server)`, then wipes the plaintext buffer. If persistence is
   needed for reconnect, store only DPAPI-encrypted, never plaintext.
5. Rotation: submit new ciphertext (old DPAPI entry replaced); key
   rotation re-registers the public key and invalidates old ciphertext.
   Disconnect: engine shuts down MT5 session and deletes stored secret.

## Account safety rules

- **Demo:** connection + read-only inspection allowed (existing behaviour).
- **Real:** profile setup allowed. Connection requires (a) engine-side
  config flag `allow_real_readonly = true` set locally on the VPS — the
  dashboard cannot set it — and (b) explicit dashboard confirmation
  naming server + masked login. Initially read-only; order methods remain
  disabled in code, not just hidden in UI.
- Existing demo-only validation is preserved: default config still
  rejects non-demo. The flag above is a deliberate, separate, auditable
  exception path — not a silent behaviour change.
- Exact server + login + symbol are identified per profile; no silent
  substitution of account or symbol (existing rule preserved).
- Login numbers masked everywhere (`12***78`); full login only inside
  the engine process and the encrypted payload.
- Only the authenticated owner can control their registered engine;
  every command carries user/engine IDs and is audit-logged.
