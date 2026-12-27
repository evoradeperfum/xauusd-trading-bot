"""Data validation gate: performance research requires genuine data."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path

from xauusd_bot.domain.types import Timeframe
from xauusd_bot.market_data.quality import validate_bars
from xauusd_bot.market_data.storage import MarketDataStore


@dataclass
class GateResult:
    passed: bool
    symbol: str
    timeframe: str
    environment: str
    records: int = 0
    start_ms: int | None = None
    end_ms: int | None = None
    quality_status: str = "no_data"
    reasons: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


def check_data_gate(store_root: Path, symbol: str = "XAUUSD",
                    timeframe: Timeframe = Timeframe.M15,
                    environment: str = "demo", min_records: int = 5000) -> GateResult:
    result = GateResult(False, symbol, timeframe.value, environment)
    if not store_root.is_dir():
        result.reasons.append(
            f"No market-data store at {store_root}. Actual MT5 collection "
            "has not run (Windows probe pending). Performance evaluation "
            "is blocked; mock/synthetic data must not be used.")
        return result
    store = MarketDataStore(store_root)
    try:
        bars = store.read_bars(symbol, timeframe, environment, 0, 2**62)
    finally:
        store.close()
    result.records = len(bars)
    if not bars:
        result.reasons.append(
            f"No {environment} {symbol} {timeframe.value} bars stored. "
            "Run the Windows probe + collect first.")
        return result
    result.start_ms, result.end_ms = bars[0].ts_utc_ms, bars[-1].ts_utc_ms
    quality = validate_bars(bars, timeframe)
    result.quality_status = quality.status
    if len(bars) < min_records:
        result.reasons.append(f"Only {len(bars)} records (< {min_records} minimum).")
    if quality.invalid_ohlc or quality.invalid_prices or quality.duplicates:
        result.reasons.append(
            f"Quality issues: invalid_ohlc={quality.invalid_ohlc} "
            f"invalid_prices={quality.invalid_prices} duplicates={quality.duplicates}.")
    if all(b.spread_points == 0 for b in bars):
        result.reasons.append("Spread data absent (all zero); cost modeling impossible.")
    result.passed = not result.reasons
    return result
