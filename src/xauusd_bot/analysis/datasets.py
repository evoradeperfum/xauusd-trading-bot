"""Chronological train/validation/test splits — no random leakage."""
from __future__ import annotations

from dataclasses import dataclass

from xauusd_bot.domain.types import Bar


@dataclass(frozen=True)
class DatasetSplit:
    train: list[Bar]
    validation: list[Bar]
    test: list[Bar]
    embargo_bars: int


def chronological_split(bars: list[Bar], train_frac: float = 0.6,
                        validation_frac: float = 0.2,
                        embargo_bars: int = 0) -> DatasetSplit:
    """Strict time order; embargo gap between segments prevents label /
    feature overlap leakage. Raises on unsorted input."""
    if any(bars[i].ts_utc_ms > bars[i + 1].ts_utc_ms for i in range(len(bars) - 1)):
        raise ValueError("bars must be chronologically sorted")
    if not (0 < train_frac < 1 and 0 <= validation_frac < 1
            and train_frac + validation_frac < 1):
        raise ValueError("invalid split fractions")
    n = len(bars)
    train_end = int(n * train_frac)
    val_start = train_end + embargo_bars
    val_end = val_start + int(n * validation_frac)
    test_start = val_end + embargo_bars
    return DatasetSplit(bars[:train_end], bars[val_start:val_end],
                        bars[test_start:], embargo_bars)
