"""Market structure: causal swing detection, BOS/CHoCH.

A swing at index i is only *confirmed* at i+strength (needs right-side
bars). Events are timestamped at confirmation, never backdated — no
look-ahead.
"""
from __future__ import annotations

from dataclasses import dataclass

from xauusd_bot.domain.types import Bar


@dataclass(frozen=True)
class Swing:
    index: int
    confirmed_index: int
    ts_ms: int
    price: float
    kind: str  # swing_high | swing_low


@dataclass(frozen=True)
class StructureEvent:
    index: int
    ts_ms: int
    kind: str  # BOS_UP | BOS_DOWN | CHOCH_UP | CHOCH_DOWN
    price: float


def find_swings(bars: list[Bar], strength: int = 2) -> list[Swing]:
    swings: list[Swing] = []
    for i in range(strength, len(bars) - strength):
        window = bars[i - strength:i + strength + 1]
        if bars[i].high >= max(b.high for b in window) and \
                bars[i].high > bars[i - 1].high and bars[i].high > bars[i + 1].high:
            swings.append(Swing(i, i + strength, bars[i].ts_utc_ms, bars[i].high, "swing_high"))
        if bars[i].low <= min(b.low for b in window) and \
                bars[i].low < bars[i - 1].low and bars[i].low < bars[i + 1].low:
            swings.append(Swing(i, i + strength, bars[i].ts_utc_ms, bars[i].low, "swing_low"))
    return swings


def trend_from_swings(swings: list[Swing]) -> str:
    highs = [s.price for s in swings if s.kind == "swing_high"]
    lows = [s.price for s in swings if s.kind == "swing_low"]
    if len(highs) >= 2 and len(lows) >= 2:
        if highs[-1] > highs[-2] and lows[-1] > lows[-2]:
            return "uptrend_hh_hl"
        if highs[-1] < highs[-2] and lows[-1] < lows[-2]:
            return "downtrend_lh_ll"
    return "range_or_unknown"


def structure_events(bars: list[Bar], strength: int = 2) -> list[StructureEvent]:
    """BOS = close beyond last confirmed swing with prevailing trend;
    CHoCH = close beyond swing against prevailing trend."""
    swings = find_swings(bars, strength)
    events: list[StructureEvent] = []
    confirmed: list[Swing] = []
    swing_iter = iter(sorted(swings, key=lambda s: s.confirmed_index))
    pending = next(swing_iter, None)
    for i, bar in enumerate(bars):
        while pending is not None and pending.confirmed_index <= i:
            confirmed.append(pending)
            pending = next(swing_iter, None)
        if not confirmed:
            continue
        trend = trend_from_swings(confirmed)
        highs = [s for s in confirmed if s.kind == "swing_high"]
        lows = [s for s in confirmed if s.kind == "swing_low"]
        if highs and bar.close > highs[-1].price:
            kind = "CHOCH_UP" if trend == "downtrend_lh_ll" else "BOS_UP"
            events.append(StructureEvent(i, bar.ts_utc_ms, kind, bar.close))
            confirmed = [s for s in confirmed if s is not highs[-1]]
        elif lows and bar.close < lows[-1].price:
            kind = "CHOCH_DOWN" if trend == "uptrend_hh_hl" else "BOS_DOWN"
            events.append(StructureEvent(i, bar.ts_utc_ms, kind, bar.close))
            confirmed = [s for s in confirmed if s is not lows[-1]]
    return events
