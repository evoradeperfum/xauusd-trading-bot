"""Trade-setup model. Research only — never sent to execution."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class SetupDirection(Enum):
    BUY = "BUY"
    SELL = "SELL"


@dataclass(frozen=True)
class TradeSetup:
    strategy: str
    direction: SetupDirection
    symbol: str
    timeframe: str
    signal_ts_ms: int
    entry: float
    stop_loss: float
    take_profit: float
    atr: float
    reasons: tuple[str, ...] = ()
    # Confidence only when statistically calibrated out-of-sample; None otherwise.
    confidence: float | None = None

    @property
    def risk(self) -> float:
        return abs(self.entry - self.stop_loss)

    @property
    def reward(self) -> float:
        return abs(self.take_profit - self.entry)

    @property
    def risk_reward(self) -> float:
        return self.reward / self.risk if self.risk > 0 else 0.0

    def validate(self, min_rr: float = 2.0) -> list[str]:
        errors: list[str] = []
        if self.risk <= 0:
            errors.append("zero_risk_distance")
        if self.direction is SetupDirection.BUY:
            if not (self.stop_loss < self.entry < self.take_profit):
                errors.append("invalid_buy_levels")
        else:
            if not (self.take_profit < self.entry < self.stop_loss):
                errors.append("invalid_sell_levels")
        if self.risk_reward < min_rr:
            errors.append(f"rr_below_minimum_{self.risk_reward:.2f}")
        if self.atr <= 0:
            errors.append("invalid_atr")
        return errors


def make_setup(strategy: str, direction: SetupDirection, symbol: str,
               timeframe: str, signal_ts_ms: int, entry: float,
               atr_value: float, sl_atr_mult: float = 1.5,
               rr_target: float = 2.0,
               reasons: tuple[str, ...] = ()) -> TradeSetup:
    """ATR-based SL, RR-target TP. No pip assumptions, no broker specs."""
    risk = atr_value * sl_atr_mult
    if direction is SetupDirection.BUY:
        sl, tp = entry - risk, entry + risk * rr_target
    else:
        sl, tp = entry + risk, entry - risk * rr_target
    return TradeSetup(strategy, direction, symbol, timeframe, signal_ts_ms,
                      entry, sl, tp, atr_value, reasons)
