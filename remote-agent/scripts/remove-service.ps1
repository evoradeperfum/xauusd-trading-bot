# Remove the XAUUSD remote agent Windows service (elevated PowerShell).
$ErrorActionPreference = "Stop"
sc.exe stop XAUUSDBotRemoteAgent
.venv\Scripts\python -m xauusd_bot.remote_agent.windows_service remove
Write-Host "Service removed. Agent state/keys remain in data\agent until deleted manually."
