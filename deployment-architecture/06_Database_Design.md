# 06 — Database Design (PostgreSQL, control plane)

Engine-local SQLite/Parquet (Phase 2) is unchanged; Postgres holds
dashboard/control-plane data only. No plaintext broker credentials, ever.

| Table | Key fields | Notes |
|---|---|---|
| `users` | id, email, password_hash (argon2id), created_at | or managed-auth reference |
| `sessions` | id, user_id, expires_at | database sessions, revocable |
| `engines` | id, user_id, name, public_key_x25519, public_key_ed25519, paired_at, last_heartbeat_at, status | one owner per engine |
| `account_profiles` | id, user_id, engine_id, label, mode (demo/real), broker_server, login_masked, symbol, created_at | full login not stored |
| `credential_envelopes` | id, profile_id, ciphertext, created_at, delivered_at, deleted_at | ciphertext only; deleted after ack |
| `commands` | id (uuid), user_id, engine_id, action, params_json (no secrets), status, issued_at, expires_at, ack_at, result_json | idempotency + audit |
| `events` | id, engine_id, type, payload_json, created_at | append-only; tick events sampled/not all persisted |
| `account_snapshots` | id, profile_id, balance, equity, margin, free_margin, margin_level, classification, captured_at | masked login only |
| `market_snapshots` | id, engine_id, symbol, bid, ask, spread, broker_ts, captured_at | latest + sampled history |
| `audit_log` | id, user_id, engine_id, action, detail_json, ip, created_at | immutable, no secrets |
| `settings` | id, user_id/engine_id, key, value_json, version, updated_at | engine-acknowledged version tracked |

Rules: foreign keys + owner scoping on every query; row-level checks in
API layer (and RLS if Supabase); migrations versioned in repo; backups
enabled on the managed Postgres; retention policy for events/logs
(e.g. 90 days) decided before Stage 8.
