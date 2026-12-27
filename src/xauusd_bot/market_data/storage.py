"""SQLite metadata + partitioned Parquet datasets.

Layout: {root}/{environment}/{symbol}/{timeframe}/year=YYYY/month=MM/data.parquet
Demo and Real datasets are separated by the environment partition and
recorded in metadata — never mixed silently.
"""
from __future__ import annotations

import json
import sqlite3
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from xauusd_bot.domain.types import Bar, Tick, Timeframe


@dataclass(frozen=True)
class DatasetMeta:
    broker: str
    environment: str  # demo | real
    symbol: str
    timeframe: str
    collected_at_ms: int
    start_ms: int
    end_ms: int
    records: int
    quality_status: str
    warnings: str = ""


class MarketDataStore:
    def __init__(self, root: Path) -> None:
        self._root = root
        root.mkdir(parents=True, exist_ok=True)
        self._db = sqlite3.connect(str(root / "metadata.sqlite"))
        self._db.execute(
            """CREATE TABLE IF NOT EXISTS datasets (
                id INTEGER PRIMARY KEY AUTOINCREMENT, broker TEXT, environment TEXT,
                symbol TEXT, timeframe TEXT, collected_at_ms INTEGER,
                start_ms INTEGER, end_ms INTEGER, records INTEGER,
                quality_status TEXT, warnings TEXT)""")
        self._db.execute(
            """CREATE TABLE IF NOT EXISTS collection_state (
                symbol TEXT, timeframe TEXT, environment TEXT,
                last_ts_ms INTEGER, updated_at_ms INTEGER,
                PRIMARY KEY (symbol, timeframe, environment))""")
        self._db.commit()

    # -- state --------------------------------------------------------------
    def last_collected_ms(self, symbol: str, timeframe: str, environment: str) -> int | None:
        row = self._db.execute(
            "SELECT last_ts_ms FROM collection_state WHERE symbol=? AND timeframe=? AND environment=?",
            (symbol, timeframe, environment)).fetchone()
        return int(row[0]) if row else None

    def _set_state(self, symbol: str, timeframe: str, environment: str, last_ts_ms: int) -> None:
        self._db.execute(
            "INSERT INTO collection_state VALUES (?,?,?,?,?) "
            "ON CONFLICT(symbol,timeframe,environment) DO UPDATE SET "
            "last_ts_ms=excluded.last_ts_ms, updated_at_ms=excluded.updated_at_ms",
            (symbol, timeframe, environment, last_ts_ms, int(time.time() * 1000)))
        self._db.commit()

    def record_dataset(self, meta: DatasetMeta) -> None:
        self._db.execute(
            "INSERT INTO datasets (broker,environment,symbol,timeframe,collected_at_ms,"
            "start_ms,end_ms,records,quality_status,warnings) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (meta.broker, meta.environment, meta.symbol, meta.timeframe,
             meta.collected_at_ms, meta.start_ms, meta.end_ms, meta.records,
             meta.quality_status, meta.warnings))
        self._db.commit()

    def datasets(self) -> list[dict]:
        cols = ["broker", "environment", "symbol", "timeframe", "collected_at_ms",
                "start_ms", "end_ms", "records", "quality_status", "warnings"]
        rows = self._db.execute(f"SELECT {','.join(cols)} FROM datasets").fetchall()
        return [dict(zip(cols, row)) for row in rows]

    # -- parquet --------------------------------------------------------------
    def _partition_path(self, environment: str, symbol: str, timeframe: str, ts_ms: int) -> Path:
        dt = datetime.fromtimestamp(ts_ms / 1000, tz=UTC)
        return (self._root / environment / symbol / timeframe
                / f"year={dt.year}" / f"month={dt.month:02d}" / "data.parquet")

    def write_bars(self, bars: list[Bar], environment: str) -> int:
        if not bars:
            return 0
        import pyarrow as pa
        import pyarrow.parquet as pq

        by_partition: dict[Path, list[Bar]] = {}
        for bar in bars:
            path = self._partition_path(environment, bar.symbol, bar.timeframe.value, bar.ts_utc_ms)
            by_partition.setdefault(path, []).append(bar)
        written = 0
        for path, chunk in by_partition.items():
            existing = self._read_bars_file(path) if path.is_file() else []
            merged = {b.ts_utc_ms: b for b in existing}
            for bar in chunk:
                merged[bar.ts_utc_ms] = bar
            rows = [merged[k] for k in sorted(merged)]
            table = pa.table({
                "ts_utc_ms": [b.ts_utc_ms for b in rows],
                "ts_server_raw": [b.ts_server_raw for b in rows],
                "symbol": [b.symbol for b in rows],
                "timeframe": [b.timeframe.value for b in rows],
                "open": [b.open for b in rows], "high": [b.high for b in rows],
                "low": [b.low for b in rows], "close": [b.close for b in rows],
                "tick_volume": [b.tick_volume for b in rows],
                "real_volume": [b.real_volume for b in rows],
                "spread_points": [b.spread_points for b in rows],
            })
            path.parent.mkdir(parents=True, exist_ok=True)
            pq.write_table(table, path)
            written += len(chunk)
        last = max(b.ts_utc_ms for b in bars)
        self._set_state(bars[0].symbol, bars[0].timeframe.value, environment, last)
        return written

    def _read_bars_file(self, path: Path) -> list[Bar]:
        import pyarrow.parquet as pq
        data = pq.read_table(path).to_pylist()
        return [Bar(symbol=r["symbol"], timeframe=Timeframe(r["timeframe"]),
                    ts_utc_ms=r["ts_utc_ms"], ts_server_raw=r["ts_server_raw"],
                    open=r["open"], high=r["high"], low=r["low"], close=r["close"],
                    tick_volume=r["tick_volume"], real_volume=r["real_volume"],
                    spread_points=r["spread_points"]) for r in data]

    def read_bars(self, symbol: str, timeframe: Timeframe, environment: str,
                  start_ms: int, end_ms: int) -> list[Bar]:
        base = self._root / environment / symbol / timeframe.value
        if not base.is_dir():
            return []
        out: list[Bar] = []
        for path in sorted(base.rglob("data.parquet")):
            out.extend(b for b in self._read_bars_file(path)
                       if start_ms <= b.ts_utc_ms <= end_ms)
        return sorted(out, key=lambda b: b.ts_utc_ms)

    def write_ticks(self, ticks: list[Tick], environment: str) -> int:
        if not ticks:
            return 0
        import pyarrow as pa
        import pyarrow.parquet as pq

        by_partition: dict[Path, list[Tick]] = {}
        for tick in ticks:
            path = self._partition_path(environment, tick.symbol, "TICKS", tick.ts_utc_ms)
            by_partition.setdefault(path, []).append(tick)
        for path, chunk in by_partition.items():
            existing = []
            if path.is_file():
                existing = pq.read_table(path).to_pylist()
            rows = existing + [{
                "ts_utc_ms": t.ts_utc_ms, "ts_server_raw": t.ts_server_raw,
                "symbol": t.symbol, "bid": t.bid, "ask": t.ask, "last": t.last,
                "volume": t.volume, "flags": t.flags} for t in chunk]
            seen: set[tuple] = set()
            deduped = []
            for row in sorted(rows, key=lambda r: r["ts_utc_ms"]):
                key = (row["ts_utc_ms"], row["bid"], row["ask"])
                if key not in seen:
                    seen.add(key)
                    deduped.append(row)
            path.parent.mkdir(parents=True, exist_ok=True)
            pq.write_table(pa.Table.from_pylist(deduped), path)
        return len(ticks)

    def close(self) -> None:
        self._db.close()
