# Install the XAUUSD remote agent as a Windows service.
# Run in an elevated PowerShell ONCE for installation; the service itself
# runs without administrator privileges. Review before running.
$ErrorActionPreference = "Stop"
$Repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $Repo
python -m venv .venv
.venv\Scripts\pip install -r requirements-agent.txt
.venv\Scripts\pip install -e .
# Register service (auto-start, restart on failure x3)
.venv\Scripts\python -m xauusd_bot.remote_agent.windows_service install
sc.exe config XAUUSDBotRemoteAgent start= auto
sc.exe failure XAUUSDBotRemoteAgent reset= 86400 actions= restart/5000/restart/15000/restart/60000
Write-Host "Installed. Start with: sc.exe start XAUUSDBotRemoteAgent"
