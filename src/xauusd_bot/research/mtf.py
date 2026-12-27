"""Multi-timeframe alignment without look-ahead.

A higher-timeframe bar is usable only after it has closed:
bar_start + timeframe_seconds <= decision_time.
"""
from __future__ import annotations

from xauusd_bot.analysis.features import ema
from xauusd_bot.domain.types import TIMEFRAME_SECONDS, Bar, Timeframe

RESEARCH_TIMEFRAMES = [Timeframe.M5, Timeframe.M15, Timeframe.M30,
                       Timeframe.H1, Timeframe.H4]


def closed_bars(bars: list[Bar], timeframe: Timeframe,
                decision_ts_ms: int) -> list[Bar]:
    step_ms = TIMEFRAME_SECONDS[timeframe] * 1000
    return [b for b in bars if b.ts_utc_ms + step_ms <= decision_ts_ms]


def htf_trend(bars: list[Bar], timeframe: Timeframe, decision_ts_ms: int,
              fast: int = 20, slow: int = 50) -> int:
    usable = closed_bars(bars, timeframe, decision_ts_ms)
    if len(usable) < slow:
        return 0
    closes = [b.close for b in usable]
    fast_ema, slow_ema = ema(closes, fast)[-1], ema(closes, slow)[-1]
    if fast_ema is None or slow_ema is None:
        return 0
    return 1 if fast_ema > slow_ema else -1 if fast_ema < slow_ema else 0


def mtf_confirmation(bars_by_tf: dict[Timeframe, list[Bar]],
                     decision_ts_ms: int) -> dict[str, int]:
    return {tf.value: htf_trend(bars, tf, decision_ts_ms)
            for tf, bars in bars_by_tf.items()}
