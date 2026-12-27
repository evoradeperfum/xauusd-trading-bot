"""BrokerGateway protocol (phase2-architecture/08, section 3).

Only the future MT5 adapter may import ``MetaTrader5``. Write methods are
part of the interface but must raise ``NotImplementedError`` until the demo
step is separately approved.
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from xauusd_bot.domain.types import (
    AccountState,
    Bar,
    Deal,
    OrderIntent,
    OrderResult,
    Position,
    SymbolRef,
    SymbolSpec,
    TerminalState,
    Tick,
    Timeframe,
)


@runtime_checkable
class BrokerGateway(Protocol):
    def connect(self) -> TerminalState: ...

    def disconnect(self) -> None: ...

    def account(self) -> AccountState: ...

    def discover_symbols(self, pattern: str) -> list[SymbolRef]: ...

    def symbol_spec(self, symbol: str) -> SymbolSpec: ...

    def tick(self, symbol: str) -> Tick: ...

    def bars(
        self, symbol: str, timeframe: Timeframe, start_utc_ms: int, end_utc_ms: int
    ) -> list[Bar]: ...

    def ticks(self, symbol: str, start_utc_ms: int, end_utc_ms: int) -> list[Tick]: ...

    def positions(self) -> list[Position]: ...

    def history_deals(self, start_utc_ms: int, end_utc_ms: int) -> list[Deal]: ...

    # --- Write side: disabled until the demo step is separately approved ---
    def place_order(self, intent: OrderIntent) -> OrderResult: ...

    def modify_position(
        self, ticket: int, stop_loss: float, take_profit: float
    ) -> OrderResult: ...

    def close_position(self, ticket: int) -> OrderResult: ...
