# Phase 3.1 one-click Windows validation (read-only; no orders).
# Prereq: MT5 open, logged into Exness Standard Cent DEMO, XAUUSD visible.
$ErrorActionPreference = "Continue"
Set-Location (Split-Path $PSScriptRoot -Parent)
if (-not (Test-Path .venv)) { py -3.11 -m venv .venv }
.venv\Scripts\pip install -r requirements-windows.txt
.venv\Scripts\pip install -e .
if (-not (Test-Path config.toml)) { Copy-Item config.example.toml config.toml }
.venv\Scripts\python -m xauusd_bot --config config.toml probe --output probe_report.json
if ($LASTEXITCODE -ne 0) { Write-Host "PROBE FAILED - send probe_report.json"; exit 1 }
.venv\Scripts\python -m xauusd_bot --config config.toml collect --timeframe M15 --days 365
.venv\Scripts\python -m xauusd_bot --config config.toml validate-data --timeframe M15
Write-Host "Done. Send: probe_report.json, collection_report.json, data_quality_report.json"
