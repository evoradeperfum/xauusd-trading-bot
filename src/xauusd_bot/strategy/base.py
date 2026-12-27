"""Strategy protocol (doc 08, section 6).

The context contains only closed bars up to the current bar — future bars
are structurally absent (no-lookahead by construction). Strategies must be
deterministic pure functions: no wall-clock, no I/O, no hidden state.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable

from xauusd_bot.domain.types import AccountState, Bar, Position, Signal, Timeframe


@dataclass(frozen=True)
class StrategyContext:
    symbol: str
    bars: dict[Timeframe, tuple[Bar, ...]]  # closed bars only, oldest first
    account: AccountState
    open_positions: tuple[Position, ...] = ()
    analysis: dict[str, float] = field(default_factory=dict)


@runtime_checkable
class Strategy(Protocol):
    name: str
    version: str
    warmup_bars: dict[Timeframe, int]

    def evaluate(self, ctx: StrategyContext) -> Signal | None: ...
