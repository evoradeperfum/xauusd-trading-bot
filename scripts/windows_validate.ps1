# Phase 3.2 Windows validation (read-only; no orders, no passwords).
# Prereq: MT5 open, logged into Exness Standard Cent DEMO, XAUUSD in Market Watch.
$ErrorActionPreference = "Continue"
function Fail($msg) { Write-Host "ERROR: $msg" -ForegroundColor Red; exit 1 }

# 1. Windows compatibility
if ($env:OS -ne "Windows_NT") { Fail "This script must run on Windows." }
Set-Location (Split-Path $PSScriptRoot -Parent)
$py = Get-Command py -ErrorAction SilentlyContinue
if (-not $py) { Fail "Python launcher 'py' not found. Install Python 3.11+ from python.org." }

# 2. MT5 terminal running?
$terminal = Get-Process terminal64 -ErrorAction SilentlyContinue
if (-not $terminal) {
    Write-Host "WARNING: MT5 terminal (terminal64.exe) not detected running." -ForegroundColor Yellow
    Write-Host "Open MT5 and log into the Exness DEMO account, then re-run. Continuing to probe will fail."
}

# 3. Virtual environment (safe create/reuse)
if (-not (Test-Path .venv\Scripts\python.exe)) {
    py -3.11 -m venv .venv
    if ($LASTEXITCODE -ne 0) { Fail "venv creation failed (need Python 3.11+)." }
}
.venv\Scripts\python -m pip install --upgrade pip | Out-Null
.venv\Scripts\pip install -r requirements-windows.txt
if ($LASTEXITCODE -ne 0) { Fail "Dependency install failed (check internet)." }
.venv\Scripts\pip install -e . | Out-Null

# 4. Verify MT5 package import
.venv\Scripts\python -c "import MetaTrader5; print('MetaTrader5 package OK')"
if ($LASTEXITCODE -ne 0) { Fail "MetaTrader5 package import failed." }

if (-not (Test-Path config.toml)) { Copy-Item config.example.toml config.toml }

# 5. Probe: stops on real/contest/unknown account or missing XAUUSD.
.venv\Scripts\python -m xauusd_bot --config config.toml probe --output probe_report.json
if ($LASTEXITCODE -ne 0) {
    Fail "PROBE FAILED (account not DEMO, XAUUSD missing, or terminal unavailable). Send probe_report.json. Collection NOT attempted."
}
$probe = Get-Content probe_report.json -Raw | ConvertFrom-Json
if ($probe.account.classification -ne "demo") {
    Fail "Account classification is '$($probe.account.classification)', not demo. Stopping."
}
if ($probe.symbol.name -ne "XAUUSD") { Fail "Exact XAUUSD symbol not verified. Stopping." }
Write-Host "Probe OK: DEMO account, XAUUSD verified." -ForegroundColor Green

# 6. Collect ~365 days M15 (incremental, resumable; incomplete candle excluded)
.venv\Scripts\python -m xauusd_bot --config config.toml collect --timeframe M15 --days 365
if ($LASTEXITCODE -ne 0) { Fail "Collection failed (connection/history). Re-run to resume; send any output." }

# 7. Quality + research gate reports
.venv\Scripts\python -m xauusd_bot --config config.toml validate-data --timeframe M15
if ($LASTEXITCODE -eq 3) {
    Write-Host "Data gate FAILED - see collection_report.json reasons. Research must not run." -ForegroundColor Yellow
} elseif ($LASTEXITCODE -eq 0) {
    Write-Host "Data gate PASSED - eligible for strategy research." -ForegroundColor Green
}
Write-Host "Reports in repo root: probe_report.json, collection_report.json, data_quality_report.json"
Write-Host "Safe to share: login is masked, no passwords are stored in reports."
