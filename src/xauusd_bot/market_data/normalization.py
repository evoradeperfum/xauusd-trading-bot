"""Normalization + server-time offset measurement.

Broker timestamps are preserved raw (`ts_server_raw`). UTC conversion
uses a measured offset only; uncertain timestamps are flagged, never
silently converted.
"""
from __future__ import annotations

import statistics
import time

from xauusd_bot.domain.types import Bar, Tick


def measure_server_offset_ms(samples: list[tuple[int, int]]) -> int | None:
    """Median offset from (server_ms, local_utc_ms) live-tick samples."""
    if not samples:
        return None
    offsets = [server - local for server, local in samples]
    return int(statistics.median(offsets))


def sample_offset(gateway, symbol: str, n: int = 5) -> int | None:
    samples = []
    for _ in range(n):
        tick = gateway.tick(symbol)
        samples.append((tick.ts_server_raw, int(time.time() * 1000)))
    return measure_server_offset_ms(samples)


def dedupe_bars(bars: list[Bar]) -> tuple[list[Bar], int]:
    seen: dict[int, Bar] = {}
    duplicates = 0
    for bar in sorted(bars, key=lambda b: b.ts_utc_ms):
        if bar.ts_utc_ms in seen:
            duplicates += 1
            continue
        seen[bar.ts_utc_ms] = bar
    return [seen[k] for k in sorted(seen)], duplicates


def dedupe_ticks(ticks: list[Tick]) -> tuple[list[Tick], int]:
    seen: set[tuple[int, float, float]] = set()
    out: list[Tick] = []
    duplicates = 0
    for tick in sorted(ticks, key=lambda t: t.ts_utc_ms):
        key = (tick.ts_utc_ms, tick.bid, tick.ask)
        if key in seen:
            duplicates += 1
            continue
        seen.add(key)
        out.append(tick)
    return out, duplicates
