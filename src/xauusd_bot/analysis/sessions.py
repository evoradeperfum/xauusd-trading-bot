"""Session/volatility analysis with configurable UTC windows.

Windows are research conventions, NOT verified broker sessions. DST:
London/New York local times shift; UTC windows must be adjusted by the
researcher or derived per-date — this module never assumes fixed broker
availability.
"""
from __future__ import annotations

import statistics
from dataclasses import dataclass
from datetime import UTC, datetime

from xauusd_bot.domain.types import Bar

DEFAULT_WINDOWS_UTC: dict[str, tuple[int, int]] = {
    "asian": (0, 8), "london": (8, 16), "new_york": (13, 21),
    "london_new_york_overlap": (13, 16),
}


@dataclass(frozen=True)
class SessionStats:
    session: str
    bars: int
    mean_range: float
    mean_abs_return: float
    mean_spread_points: float


def session_of(ts_utc_ms: int, windows: dict[str, tuple[int, int]] | None = None) -> list[str]:
    hour = datetime.fromtimestamp(ts_utc_ms / 1000, tz=UTC).hour
    return [name for name, (start, end) in (windows or DEFAULT_WINDOWS_UTC).items()
            if start <= hour < end]


def analyze_sessions(bars: list[Bar],
                     windows: dict[str, tuple[int, int]] | None = None) -> list[SessionStats]:
    windows = windows or DEFAULT_WINDOWS_UTC
    grouped: dict[str, list[Bar]] = {name: [] for name in windows}
    for bar in bars:
        for name in session_of(bar.ts_utc_ms, windows):
            grouped[name].append(bar)
    stats = []
    for name, group in grouped.items():
        if not group:
            stats.append(SessionStats(name, 0, 0.0, 0.0, 0.0))
            continue
        ranges = [b.high - b.low for b in group]
        abs_rets = [abs(b.close - b.open) / b.open for b in group if b.open > 0]
        stats.append(SessionStats(
            name, len(group), statistics.fmean(ranges),
            statistics.fmean(abs_rets) if abs_rets else 0.0,
            statistics.fmean([float(b.spread_points) for b in group])))
    return stats


def daily_volatility(bars: list[Bar]) -> dict[str, float]:
    by_day: dict[str, list[Bar]] = {}
    for bar in bars:
        day = datetime.fromtimestamp(bar.ts_utc_ms / 1000, tz=UTC).date().isoformat()
        by_day.setdefault(day, []).append(bar)
    return {day: (max(b.high for b in group) - min(b.low for b in group))
            for day, group in sorted(by_day.items())}
