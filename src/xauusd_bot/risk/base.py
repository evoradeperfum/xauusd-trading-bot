"""RiskManager protocol (doc 08, section 7).

Interface only in Step 1 — no position sizing and no risk parameters are
implemented prematurely. The future engine receives no previous-outcome
input for sizing, so martingale/grid/loss-based increases are
unrepresentable by construction.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, runtime_checkable

from xauusd_bot.domain.types import OrderIntent, Signal


@dataclass(frozen=True)
class RiskDecision:
    approved: bool
    code: str  # "OK" or a rejection code such as "R-07"
    reason: str = ""
    intent: OrderIntent | None = None  # present only when approved


@runtime_checkable
class RiskManager(Protocol):
    def evaluate(self, signal: Signal) -> RiskDecision:
        """Independently approve (with OrderIntent) or reject a signal."""
        ...

    def halt(self, reason: str) -> None:
        """Latch the halt state. Resuming is always a manual action."""
        ...

    @property
    def halted(self) -> bool: ...
