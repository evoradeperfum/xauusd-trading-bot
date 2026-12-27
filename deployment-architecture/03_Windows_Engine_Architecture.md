# 03 — Windows Engine Architecture (VPS)

The existing Python modular monolith remains the core. A new
`remote_agent` module is added beside it — the engine is not rewritten and
stays independent of dashboard technology.

```mermaid
flowchart TD
  AGENT[remote_agent<br/>WSS client, command verifier] --> CORE[Engine core<br/>lifecycle, config, logging]
  CORE --> GW[ReadOnlyMT5Gateway] --> MT5[MT5 terminal] --> EX[Exness]
  CORE --> RISK[RiskManager - veto, later steps]
  CORE --> EXEC[ExecutionService - DISABLED]
  AGENT --> DPAPI[Windows DPAPI<br/>engine keys, stored secrets]
  CORE --> LOCAL[(SQLite + Parquet<br/>engine-local)]
```

## Remote agent responsibilities

- Outbound WSS connection to the control plane (no inbound ports, no
  public exposure of MT5/engine). Automatic reconnect with bounded
  exponential backoff + jitter; never an infinite tight loop.
- Engine registration + authentication (doc 04), heartbeat every 10s
  (configurable) with state payload (six-state model, doc 01).
- Reports: MT5 status, account snapshot (masked login), symbol specs,
  bid/ask ticks (throttled, e.g. max 2/s), events/logs, command results.
- Receives commands, **independently validates** each one (signature,
  expiry, nonce/idempotency, authorisation scope, parameter schema,
  engine state, risk restrictions), executes, acknowledges with result.
- Decrypts broker credentials in-process only (doc 05); persists secrets
  solely via DPAPI; never logs them.
- Runs as a Windows service / scheduled task with auto-restart; survives
  dashboard closure — the browser session has no effect on the engine.

## Safe-disconnection policy

- Backend/WSS loss: engine keeps its current safe state; in monitoring
  mode it continues read-only monitoring locally and buffers events
  (bounded) for replay. It does **not** accept new commands while offline.
- Commands carry expiry (default 30s); anything arriving stale after a
  reconnect is rejected, not executed.
- MT5/broker loss: fail closed, report state, bounded reconnect attempts,
  no order path exists to make unsafe.
- If trading is ever enabled in a later phase, disconnection policy must
  be re-approved then (positions keep server-side SL/TP per Phase 2).
