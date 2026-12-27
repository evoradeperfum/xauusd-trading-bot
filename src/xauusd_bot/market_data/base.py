"""Market/historical data service protocols (doc 08, section 5).

Interfaces only in Step 1. Collection, validation, and storage are
implemented in Steps 3-4.
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from xauusd_bot.domain.types import Bar, Tick, Timeframe


@runtime_checkable
class MarketDataService(Protocol):
    """Live normalised data. Raises StaleDataError when data is too old."""

    def latest_tick(self, symbol: str) -> Tick: ...

    def closed_bars(self, symbol: str, timeframe: Timeframe, count: int) -> list[Bar]: ...


@runtime_checkable
class HistoricalDataService(Protocol):
    """Backfill + stored history access. Missing data is reported, never fabricated."""

    def backfill_bars(
        self, symbol: str, timeframe: Timeframe, start_utc_ms: int, end_utc_ms: int
    ) -> int:
        """Fetch, validate, and store bars. Returns number stored."""
        ...

    def backfill_ticks(self, symbol: str, start_utc_ms: int, end_utc_ms: int) -> int:
        """Fetch, validate, and store ticks where available. Returns number stored."""
        ...

    def load_bars(
        self, symbol: str, timeframe: Timeframe, start_utc_ms: int, end_utc_ms: int
    ) -> list[Bar]: ...
