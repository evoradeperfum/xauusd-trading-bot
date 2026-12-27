# Strategy Comparison — BLOCKED AT DATA GATE (2026-12-27)

No strategy was evaluated. Mandatory validation failed:
- `probe_report.json`, `collection_report.json`, `data_quality_report.json`: not found
- Genuine XAUUSD M15 dataset: absent (0 bars; minimum 5,000)
- Account classification (DEMO) and broker specifications: unverified

No in-sample, walk-forward, or out-of-sample results exist, and no
ranking is presented — producing numbers from mock/synthetic data
would violate the research rules. Targets (85% accuracy, 1:2 RR,
positive OOS expectancy) remain untested hypotheses.

## Unblock
On Windows with MT5 logged into Exness Standard Cent DEMO:
```powershell
git pull
powershell -ExecutionPolicy Bypass -File scripts\windows_validate.ps1
```
Then share the three JSON reports and the collected dataset location.
Evaluation (train/validation/untouched test, walk-forward, sensitivity,
cost impact) will run only after the gate passes.
