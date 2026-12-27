"""Feature engineering: mathematically defined, no look-ahead.

Every feature at index i uses only bars[0..i]. Warm-up values are None,
never filled with misleading substitutes. Raw data stays separate.
"""
from __future__ import annotations

import math
import statistics

from xauusd_bot.domain.types import Bar

Series = list[float | None]


def sma(values: list[float], period: int) -> Series:
    out: Series = [None] * len(values)
    for i in range(period - 1, len(values)):
        out[i] = sum(values[i - period + 1:i + 1]) / period
    return out


def ema(values: list[float], period: int) -> Series:
    out: Series = [None] * len(values)
    if len(values) < period:
        return out
    k = 2.0 / (period + 1)
    current = sum(values[:period]) / period
    out[period - 1] = current
    for i in range(period, len(values)):
        current = values[i] * k + current * (1 - k)
        out[i] = current
    return out


def rsi(closes: list[float], period: int = 14) -> Series:
    out: Series = [None] * len(closes)
    if len(closes) <= period:
        return out
    gains, losses = [], []
    for i in range(1, period + 1):
        change = closes[i] - closes[i - 1]
        gains.append(max(change, 0.0))
        losses.append(max(-change, 0.0))
    avg_gain, avg_loss = sum(gains) / period, sum(losses) / period
    out[period] = 100.0 if avg_loss == 0 else 100 - 100 / (1 + avg_gain / avg_loss)
    for i in range(period + 1, len(closes)):
        change = closes[i] - closes[i - 1]
        avg_gain = (avg_gain * (period - 1) + max(change, 0.0)) / period
        avg_loss = (avg_loss * (period - 1) + max(-change, 0.0)) / period
        out[i] = 100.0 if avg_loss == 0 else 100 - 100 / (1 + avg_gain / avg_loss)
    return out


def atr(bars: list[Bar], period: int = 14) -> Series:
    out: Series = [None] * len(bars)
    if len(bars) <= period:
        return out
    trs = []
    for i in range(1, len(bars)):
        trs.append(max(bars[i].high - bars[i].low,
                       abs(bars[i].high - bars[i - 1].close),
                       abs(bars[i].low - bars[i - 1].close)))
    current = sum(trs[:period]) / period
    out[period] = current
    for i in range(period, len(trs)):
        current = (current * (period - 1) + trs[i]) / period
        out[i + 1] = current
    return out


def macd(closes: list[float], fast: int = 12, slow: int = 26,
         signal: int = 9) -> tuple[Series, Series, Series]:
    fast_ema, slow_ema = ema(closes, fast), ema(closes, slow)
    line: Series = [None] * len(closes)
    for i in range(len(closes)):
        if fast_ema[i] is not None and slow_ema[i] is not None:
            line[i] = fast_ema[i] - slow_ema[i]  # type: ignore[operator]
    defined = [v for v in line if v is not None]
    signal_defined = ema(defined, signal)  # type: ignore[arg-type]
    signal_line: Series = [None] * len(closes)
    histogram: Series = [None] * len(closes)
    offset = len(closes) - len(defined)
    for j, value in enumerate(signal_defined):
        if value is not None:
            signal_line[offset + j] = value
            histogram[offset + j] = line[offset + j] - value  # type: ignore[operator]
    return line, signal_line, histogram


def bollinger(closes: list[float], period: int = 20,
              deviations: float = 2.0) -> tuple[Series, Series, Series]:
    middle = sma(closes, period)
    upper: Series = [None] * len(closes)
    lower: Series = [None] * len(closes)
    for i in range(period - 1, len(closes)):
        sd = statistics.pstdev(closes[i - period + 1:i + 1])
        upper[i] = middle[i] + deviations * sd  # type: ignore[operator]
        lower[i] = middle[i] - deviations * sd  # type: ignore[operator]
    return upper, middle, lower


def returns(closes: list[float]) -> Series:
    out: Series = [None] * len(closes)
    for i in range(1, len(closes)):
        out[i] = math.log(closes[i] / closes[i - 1]) if closes[i - 1] > 0 else None
    return out


def rolling_volatility(closes: list[float], period: int = 20) -> Series:
    rets = returns(closes)
    out: Series = [None] * len(closes)
    for i in range(period, len(closes)):
        window = [r for r in rets[i - period + 1:i + 1] if r is not None]
        if len(window) == period:
            out[i] = statistics.pstdev(window)
    return out


def momentum(closes: list[float], period: int = 10) -> Series:
    out: Series = [None] * len(closes)
    for i in range(period, len(closes)):
        out[i] = closes[i] - closes[i - period]
    return out


def rolling_high_low(bars: list[Bar], period: int = 20) -> tuple[Series, Series]:
    highs: Series = [None] * len(bars)
    lows: Series = [None] * len(bars)
    for i in range(period - 1, len(bars)):
        window = bars[i - period + 1:i + 1]
        highs[i] = max(b.high for b in window)
        lows[i] = min(b.low for b in window)
    return highs, lows


def candle_ratios(bar: Bar) -> dict[str, float]:
    rng = bar.high - bar.low
    if rng <= 0:
        return {"body_ratio": 0.0, "upper_wick_ratio": 0.0, "lower_wick_ratio": 0.0}
    body = abs(bar.close - bar.open)
    upper = bar.high - max(bar.open, bar.close)
    lower = min(bar.open, bar.close) - bar.low
    return {"body_ratio": body / rng, "upper_wick_ratio": upper / rng,
            "lower_wick_ratio": lower / rng}


def spread_statistics(bars: list[Bar]) -> dict[str, float]:
    spreads = [float(b.spread_points) for b in bars]
    if not spreads:
        return {"mean": 0.0, "median": 0.0, "p90": 0.0, "max": 0.0}
    ordered = sorted(spreads)
    return {"mean": statistics.fmean(spreads), "median": statistics.median(spreads),
            "p90": ordered[min(len(ordered) - 1, int(0.9 * len(ordered)))],
            "max": max(spreads)}


def mtf_trend_alignment(bars_by_tf: dict[str, list[Bar]], period: int = 20) -> dict[str, int]:
    """Sign of close vs SMA per timeframe using only closed bars given.
    Caller must pass only bars closed at decision time (no look-ahead)."""
    out: dict[str, int] = {}
    for tf, bars in bars_by_tf.items():
        closes = [b.close for b in bars]
        avg = sma(closes, period)
        last = avg[-1] if avg else None
        out[tf] = 0 if last is None else (1 if closes[-1] > last else -1 if closes[-1] < last else 0)
    return out
