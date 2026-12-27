# Data Schema
Bars: ts_utc_ms, ts_server_raw, symbol, timeframe (M1/M5/M15/M30/H1/H4/D1),
open, high, low, close, tick_volume, real_volume, spread_points.
Ticks: ts_utc_ms, ts_server_raw, symbol, bid, ask, last, volume, flags.
Raw broker timestamps always preserved; UTC = server − measured offset.
If offset is unmeasured, timestamps are unconverted and must be treated
as uncertain. Storage: `{env}/{symbol}/{timeframe}/year=/month=/data.parquet`
+ `metadata.sqlite` (datasets provenance, collection_state).
