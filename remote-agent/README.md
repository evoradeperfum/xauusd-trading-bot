# Windows Remote Agent (Stage 3)

Secure background agent connecting the Python engine to the dashboard
control plane. Outbound only, no inbound ports, runs independently of
the browser. Safe commands only; trading permission disabled.

Code: `src/xauusd_bot/remote_agent/` (identity, keystore/DPAPI, pairing,
transport + Ably adapter, heartbeat, signed-command verification, agent
lifecycle, Windows service). Tests: `tests/test_remote_agent.py`.

## Windows installation (VPS)

```powershell
git clone https://github.com/evoradeperfum/xauusd-trading-bot.git
cd xauusd-trading-bot
python -m venv .venv
.venv\Scripts\pip install -r requirements-agent.txt
.venv\Scripts\pip install -e .
# Identity/status check (no connection attempted):
.venv\Scripts\python -m xauusd_bot.remote_agent --status-only
# Optional service install (elevated PowerShell, review script first):
powershell -ExecutionPolicy Bypass -File remote-agent\scripts\install-service.ps1
# Removal:
powershell -ExecutionPolicy Bypass -File remote-agent\scripts\remove-service.ps1
```

## Example configuration (no secrets)

Agent config is code/TOML-driven (`AgentConfig`): `state_dir`,
`heartbeat_interval_seconds = 10`, reconnect bounds,
`pairing_code_ttl_seconds = 600`, `command_max_age_seconds = 30`,
`token_issuer_url` (Stage 4 backend endpoint; never an Ably root key),
`control_plane_public_key_b64` (set at pairing),
`allow_real_readonly = false` (engine-local only).

## Actual connection status

**Not connected to Ably** — no token issuer or credentials exist yet
(Stage 4). The adapter refuses to connect without one rather than
fabricating success. MT5 status is reported only from actual gateway
verification; the Windows probe remains pending.
