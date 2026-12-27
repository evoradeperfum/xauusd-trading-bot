# 04 — Communication Protocol

Transport: engine-initiated outbound **WSS** to the realtime gateway;
dashboard reads/writes via HTTPS API routes + WSS subscriptions. JSON
messages, versioned (`v: 1`), schema-validated on both sides.

## Engine registration & authentication

1. Owner creates an engine in the dashboard → one-time pairing code
   (short-lived, single-use) shown once.
2. Agent pairs over HTTPS, receives `engine_id` + engine credential
   (stored via DPAPI), and registers its **X25519 public key** for
   credential encryption plus an **Ed25519 public key** for event signing.
3. WSS connect: engine authenticates with a short-lived signed token
   (challenge-response); gateway binds the socket to `engine_id`.
4. Heartbeat every 10s; 3 missed = engine offline in dashboard.

## Commands (dashboard → engine)

```json
{
  "v": 1, "type": "command", "command_id": "uuid",
  "user_id": "uuid", "engine_id": "uuid",
  "action": "bot.start_monitoring | bot.stop | bot.pause | bot.resume |
             account.connect | account.disconnect | config.update |
             probe.run",
  "params": {}, "issued_at_utc": "...", "expires_at_utc": "+30s",
  "nonce": "random", "signature": "Ed25519 by control plane"
}
```

- Control plane signs each command; engine verifies signature, expiry,
  nonce (replay cache), idempotency (`command_id` processed once;
  duplicates return the original result), authorisation scope, and
  parameter schema. Dashboard validation alone is never trusted.
- Engine replies `command.ack` then `command.result`
  (executed/rejected/failed + reason). Every step is audit-logged.
- No command type exists for order placement. Adding one requires the
  separate trading-permission phase.

## Events (engine → dashboard)

`engine.heartbeat`, `mt5.status`, `account.snapshot` (masked login),
`market.tick` (bid/ask/spread + broker timestamp + age), `symbol.specs`,
`validation.result`, `log.event` (redacted), `risk.rejection`,
`command.ack/result`. Events are signed by the engine key; the control
plane verifies before fan-out/persistence. Tick events are throttled and
may be dropped under load (latest-wins); command/audit events are never
dropped — they are persisted in Postgres first, then fanned out.

## Sequence: connect account

```mermaid
sequenceDiagram
  participant U as User browser
  participant API as Vercel API
  participant WS as Realtime gateway
  participant E as Windows engine
  participant M as MT5/Exness
  U->>API: create profile (server, login, Demo/Real)
  U->>U: encrypt password to engine X25519 public key
  U->>API: submit ciphertext only
  API->>WS: signed account.connect command (ciphertext)
  WS->>E: deliver over engine WSS
  E->>E: verify signature/expiry/nonce, decrypt in-process
  E->>M: initialize(login, password, server)
  E->>E: classify account, validate specs (fail closed)
  E-->>WS: command.result + account.snapshot (masked)
  WS-->>U: live update
```
