# Market Data Foundation

Read-only historical pipeline: MT5 provider (existing BrokerGateway) →
normalization → validation/quality → SQLite metadata + partitioned
Parquet. Features/sessions/dataset splits in `src/xauusd_bot/analysis/`.
No signals, no strategy, no orders.

## Windows collection (after probe passes)
```powershell
.venv\Scripts\pip install -r requirements-windows.txt
.venv\Scripts\python -m xauusd_bot --config config.toml probe --output probe_report.json
.venv\Scripts\python -m xauusd_bot --config config.toml collect --timeframe M15 --days 365
.venv\Scripts\python -m xauusd_bot --config config.toml collect --timeframe TICKS --days 7
```
MT5 must be open and logged into the Exness Standard Cent **demo**
account. Collection rejects real/contest accounts (existing validation),
discovers the exact symbol (no substitution), measures server-time
offset from live ticks, and resumes incrementally on re-run.

**Actual broker validation: still pending** — probe/collect have not
been run on Windows yet; everything here is mock-tested.
