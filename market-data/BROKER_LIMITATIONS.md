# Broker Limitations
Retail XAUUSD is a broker CFD: no true traded volume (tick volume =
quote updates; real_volume usually 0). Tick history depth/retention is
broker-limited and may be unavailable for old ranges. Server timezone
offset must be measured (done at collect time) and can shift with DST.
Trading-session windows are not exposed by the MT5 Python package.
Spreads are broker-specific. Demo vs Real datasets are partitioned
separately and must never be mixed without metadata awareness.
