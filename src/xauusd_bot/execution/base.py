"""ExecutionService protocol + disabled implementation (doc 08, section 8).

SAFETY: In Step 1 there is no operational order path. The only concrete
implementation raises ``NotImplementedError`` for every order-placement or
position-modification method. Real execution is specified for the demo
step and requires separate approval.
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from xauusd_bot.domain.types import OrderIntent, OrderResult

_DISABLED = (
    "Execution is disabled: order placement/modification is not implemented "
    "in this phase and requires separate approval (demo step)."
)


@runtime_checkable
class ExecutionService(Protocol):
    def place_order(self, intent: OrderIntent) -> OrderResult: ...

    def modify_position(
        self, ticket: int, stop_loss: float, take_profit: float
    ) -> OrderResult: ...

    def close_position(self, ticket: int) -> OrderResult: ...


class DisabledExecutionService:
    """The Step 1 execution service: every write method raises."""

    def place_order(self, intent: OrderIntent) -> OrderResult:
        raise NotImplementedError(_DISABLED)

    def modify_position(
        self, ticket: int, stop_loss: float, take_profit: float
    ) -> OrderResult:
        raise NotImplementedError(_DISABLED)

    def close_position(self, ticket: int) -> OrderResult:
        raise NotImplementedError(_DISABLED)
