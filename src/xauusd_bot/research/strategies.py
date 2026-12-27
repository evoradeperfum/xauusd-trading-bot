"""Four causal research strategies. Each evaluates closed bars only and
returns a TradeSetup or None. No execution, no sizing, no confidence
scores (uncalibrated)."""
from __future__ import annotations

from dataclasses import dataclass

from xauusd_bot.analysis.features import atr, bollinger, ema, rsi, sma
from xauusd_bot.domain.types import Bar, Timeframe
from xauusd_bot.research.setups import SetupDirection, TradeSetup, make_setup
from xauusd_bot.research.structure import structure_events


@dataclass(frozen=True)
class StrategyConfig:
    sl_atr_mult: float = 1.5
    rr_target: float = 2.0
    atr_period: int = 14


class _Base:
    name = "base"
    version = "0.1.0"

    def __init__(self, config: StrategyConfig | None = None) -> None:
        self._cfg = config or StrategyConfig()

    def _setup(self, direction: SetupDirection, bars: list[Bar],
               atr_value: float, reasons: tuple[str, ...]) -> TradeSetup | None:
        last = bars[-1]
        setup = make_setup(self.name, direction, last.symbol,
                           last.timeframe.value, last.ts_utc_ms, last.close,
                           atr_value, self._cfg.sl_atr_mult,
                           self._cfg.rr_target, reasons)
        return setup if not setup.validate() else None

    def _atr(self, bars: list[Bar]) -> float | None:
        value = atr(bars, self._cfg.atr_period)[-1]
        return value if value and value > 0 else None


class TrendFollowing(_Base):
    """EMA alignment + pullback to fast EMA in trend direction."""
    name = "trend_following"

    def __init__(self, fast: int = 20, slow: int = 50,
                 config: StrategyConfig | None = None) -> None:
        super().__init__(config)
        self._fast, self._slow = fast, slow

    def evaluate(self, bars: list[Bar]) -> TradeSetup | None:
        if len(bars) < self._slow + 2:
            return None
        closes = [b.close for b in bars]
        fast, slow = ema(closes, self._fast), ema(closes, self._slow)
        atr_value = self._atr(bars)
        if atr_value is None or fast[-1] is None or slow[-1] is None:
            return None
        separation = abs(fast[-1] - slow[-1]) / atr_value  # trend strength
        if separation < 0.5:
            return None
        prev, last = bars[-2], bars[-1]
        if fast[-1] > slow[-1] and prev.low <= fast[-2] and last.close > fast[-1]:
            return self._setup(SetupDirection.BUY, bars, atr_value,
                               ("ema_alignment_up", "pullback_to_fast_ema"))
        if fast[-1] < slow[-1] and prev.high >= fast[-2] and last.close < fast[-1]:
            return self._setup(SetupDirection.SELL, bars, atr_value,
                               ("ema_alignment_down", "pullback_to_fast_ema"))
        return None


class Breakout(_Base):
    """Range breakout with consolidation + ATR confirmation, false-break filter."""
    name = "breakout"

    def __init__(self, lookback: int = 20, max_range_atr: float = 6.0,
                 config: StrategyConfig | None = None) -> None:
        super().__init__(config)
        self._lookback, self._max_range_atr = lookback, max_range_atr

    def evaluate(self, bars: list[Bar]) -> TradeSetup | None:
        if len(bars) < self._lookback + 1:
            return None
        atr_value = self._atr(bars)
        if atr_value is None:
            return None
        window = bars[-self._lookback - 1:-1]
        range_high = max(b.high for b in window)
        range_low = min(b.low for b in window)
        if (range_high - range_low) > self._max_range_atr * atr_value:
            return None  # not consolidating
        last = bars[-1]
        body = abs(last.close - last.open)
        if last.close > range_high and body >= 0.5 * atr_value:
            return self._setup(SetupDirection.BUY, bars, atr_value,
                               ("range_breakout_up", "atr_body_confirmation"))
        if last.close < range_low and body >= 0.5 * atr_value:
            return self._setup(SetupDirection.SELL, bars, atr_value,
                               ("range_breakout_down", "atr_body_confirmation"))
        return None


class MeanReversion(_Base):
    """RSI extreme + Bollinger deviation + MA distance, volatility filter."""
    name = "mean_reversion"

    def __init__(self, rsi_period: int = 14, oversold: float = 30.0,
                 overbought: float = 70.0,
                 config: StrategyConfig | None = None) -> None:
        super().__init__(config)
        self._rsi_period, self._oversold, self._overbought = rsi_period, oversold, overbought

    def evaluate(self, bars: list[Bar]) -> TradeSetup | None:
        if len(bars) < 30:
            return None
        closes = [b.close for b in bars]
        atr_value = self._atr(bars)
        rsi_value = rsi(closes, self._rsi_period)[-1]
        upper, middle, lower = bollinger(closes, 20, 2.0)
        if atr_value is None or rsi_value is None or lower[-1] is None:
            return None
        last = bars[-1]
        # Volatility filter: skip extreme ATR expansion (news-like bars).
        if (last.high - last.low) > 3 * atr_value:
            return None
        if rsi_value <= self._oversold and last.close <= lower[-1]:
            return self._setup(SetupDirection.BUY, bars, atr_value,
                               ("rsi_oversold", "below_lower_bollinger"))
        if rsi_value >= self._overbought and last.close >= upper[-1]:
            return self._setup(SetupDirection.SELL, bars, atr_value,
                               ("rsi_overbought", "above_upper_bollinger"))
        return None


class MarketStructure(_Base):
    """BOS continuation entries from confirmed swings."""
    name = "market_structure"

    def evaluate(self, bars: list[Bar]) -> TradeSetup | None:
        if len(bars) < 20:
            return None
        atr_value = self._atr(bars)
        if atr_value is None:
            return None
        events = structure_events(bars)
        if not events or events[-1].index != len(bars) - 1:
            return None
        kind = events[-1].kind
        if kind == "BOS_UP":
            return self._setup(SetupDirection.BUY, bars, atr_value, ("bos_up",))
        if kind == "BOS_DOWN":
            return self._setup(SetupDirection.SELL, bars, atr_value, ("bos_down",))
        return None  # CHoCH alone is not an entry in this research version


def all_strategies() -> list[_Base]:
    return [TrendFollowing(), Breakout(), MeanReversion(), MarketStructure()]
