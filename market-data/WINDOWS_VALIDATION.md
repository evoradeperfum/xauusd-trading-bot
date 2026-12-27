# Windows Validation Guide (Phase 3.2)

## Prerequisites
- Windows 10/11, Python 3.11+ (python.org, "py launcher" included)
- MetaTrader 5 installed, open, logged into Exness Standard Cent **DEMO**
- XAUUSD visible in Market Watch (Ctrl+M, search XAUUSD, Show)

## Run (PowerShell, repo folder)
```powershell
git pull
powershell -ExecutionPolicy Bypass -File scripts\windows_validate.ps1
```
The script checks Windows, Python, MT5 terminal process, creates/reuses
`.venv`, installs `requirements-windows.txt`, verifies the MetaTrader5
import, runs the probe, and **stops immediately** if the account is not
DEMO or exact XAUUSD is missing. Only then does it collect ~365 days of
M15 data (incremental/resumable, incomplete candle excluded) and write
reports. It never asks for or stores your password — MT5 login stays
inside the terminal.

## Reports (repo root, safe to share — login masked, no passwords)
- `probe_report.json` — connection, account classification, specs
- `collection_report.json` — bars, coverage, provenance, gate result
- `data_quality_report.json` — duplicates/gaps/invalid counts
Each carries `execution_status` (succeeded/failed/skipped) so missing
data can never be mistaken for results.

## If it fails
Send the three JSON files (or whichever exist) plus the red ERROR line.
Common causes: terminal closed, real account logged in, symbol named
with a suffix (probe lists XAU/GOLD candidates — do not rename blindly),
insufficient broker history.
