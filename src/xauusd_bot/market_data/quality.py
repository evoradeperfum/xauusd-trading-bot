"""Data validation + quality reporting. Missing prices are never invented."""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime

from xauusd_bot.domain.types import TIMEFRAME_SECONDS, Bar, Tick, Timeframe


@dataclass
class QualityReport:
    symbol: str
    timeframe: str | None
    records: int = 0
    duplicates: int = 0
    invalid_ohlc: int = 0
    invalid_prices: int = 0
    invalid_spreads: int = 0
    out_of_order: int = 0
    missing_candles: int = 0
    gaps: list[dict] = field(default_factory=list)
    incomplete_last_candle: bool = False
    status: str = "unknown"
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


def _is_weekend_gap(start_ms: int, end_ms: int) -> bool:
    """Gap spanning Sat/Sun is classified as likely market closure."""
    day = datetime.fromtimestamp(start_ms / 1000, tz=UTC)
    end_day = datetime.fromtimestamp(end_ms / 1000, tz=UTC)
    return day.weekday() >= 4 or end_day.weekday() >= 5


def validate_bars(bars: list[Bar], timeframe: Timeframe,
                  now_ms: int | None = None) -> QualityReport:
    report = QualityReport(symbol=bars[0].symbol if bars else "", timeframe=timeframe.value)
    report.records = len(bars)
    step_ms = TIMEFRAME_SECONDS[timeframe] * 1000
    seen: set[int] = set()
    previous: int | None = None
    for bar in bars:
        if bar.ts_utc_ms in seen:
            report.duplicates += 1
        seen.add(bar.ts_utc_ms)
        if previous is not None and bar.ts_utc_ms < previous:
            report.out_of_order += 1
        if previous is not None and bar.ts_utc_ms - previous > step_ms:
            missing = (bar.ts_utc_ms - previous) // step_ms - 1
            report.missing_candles += int(missing)
            report.gaps.append({
                "from_utc_ms": previous, "to_utc_ms": bar.ts_utc_ms,
                "missing": int(missing),
                "classification": "likely_market_closure" if _is_weekend_gap(previous, bar.ts_utc_ms)
                else "missing_data_or_interruption",
            })
        previous = max(previous or bar.ts_utc_ms, bar.ts_utc_ms)
        prices = (bar.open, bar.high, bar.low, bar.close)
        if any(not math.isfinite(p) or p <= 0 for p in prices):
            report.invalid_prices += 1
        elif not (bar.low <= min(bar.open, bar.close) <= max(bar.open, bar.close) <= bar.high):
            report.invalid_ohlc += 1
        if bar.spread_points < 0:
            report.invalid_spreads += 1
    if bars and now_ms is not None:
        last_close = bars[-1].ts_utc_ms + step_ms
        report.incomplete_last_candle = last_close > now_ms
    issues = (report.duplicates + report.invalid_ohlc + report.invalid_prices
              + report.invalid_spreads + report.out_of_order)
    report.status = "clean" if issues == 0 and report.missing_candles == 0 else \
        "issues_found" if issues else "gaps_present"
    if report.missing_candles:
        report.warnings.append(
            f"{report.missing_candles} missing candle(s); not filled. "
            "See gaps classification (closure vs missing/interruption).")
    return report


def validate_ticks(ticks: list[Tick]) -> QualityReport:
    report = QualityReport(symbol=ticks[0].symbol if ticks else "", timeframe=None)
    report.records = len(ticks)
    seen: set[tuple[int, float, float]] = set()
    previous: int | None = None
    for tick in ticks:
        key = (tick.ts_utc_ms, tick.bid, tick.ask)
        if key in seen:
            report.duplicates += 1
        seen.add(key)
        if previous is not None and tick.ts_utc_ms < previous:
            report.out_of_order += 1
        previous = max(previous or tick.ts_utc_ms, tick.ts_utc_ms)
        if not (math.isfinite(tick.bid) and math.isfinite(tick.ask)) or tick.bid <= 0 or tick.ask <= 0:
            report.invalid_prices += 1
        elif tick.ask < tick.bid:
            report.invalid_spreads += 1
    issues = report.duplicates + report.invalid_prices + report.invalid_spreads + report.out_of_order
    report.status = "clean" if issues == 0 else "issues_found"
    return report
