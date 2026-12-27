"""Typed records crossing module boundaries (phase2-architecture/01, section 4).

All timestamps are UTC epoch milliseconds, with the raw broker server time
retained alongside for audit. No broker specification values are defined
here — ``SymbolSpec`` is populated only from retrieved MT5 data (Step 2).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class Timeframe(Enum):
    M1 = "M1"
    M5 = "M5"
    M15 = "M15"
    M30 = "M30"
    H1 = "H1"
    H4 = "H4"
    D1 = "D1"


TIMEFRAME_SECONDS: dict[Timeframe, int] = {
    Timeframe.M1: 60, Timeframe.M5: 300, Timeframe.M15: 900,
    Timeframe.M30: 1800, Timeframe.H1: 3600, Timeframe.H4: 14400,
    Timeframe.D1: 86400,
}


class Direction(Enum):
    LONG = "long"
    SHORT = "short"


@dataclass(frozen=True)
class Tick:
    symbol: str
    ts_utc_ms: int
    ts_server_raw: int
    bid: float
    ask: float
    last: float = 0.0
    volume: float = 0.0
    flags: int = 0

    @property
    def spread(self) -> float:
        return self.ask - self.bid


@dataclass(frozen=True)
class Bar:
    symbol: str
    timeframe: Timeframe
    ts_utc_ms: int
    ts_server_raw: int
    open: float
    high: float
    low: float
    close: float
    tick_volume: int = 0
    spread_points: int = 0
    real_volume: int = 0


@dataclass(frozen=True)
class SymbolRef:
    name: str
    description: str = ""
    path: str = ""


@dataclass(frozen=True)
class SymbolSpec:
    """Retrieved contract specification. Values come from MT5, never code."""

    name: str
    digits: int
    point: float
    contract_size: float
    tick_size: float
    tick_value: float
    volume_min: float
    volume_max: float
    volume_step: float
    spread_points: int
    spread_float: bool
    stops_level_points: int
    freeze_level_points: int
    filling_mode: int
    execution_mode: int
    swap_mode: int
    swap_long: float
    swap_short: float
    swap_rollover_3days: int
    currency_base: str
    currency_profit: str
    currency_margin: str
    trade_mode: int
    retrieved_at_utc_ms: int
    visible: bool = False
    select: bool = False
    bid: float = 0.0
    ask: float = 0.0
    last: float = 0.0
    volume_limit: float = 0.0
    calc_mode: int = 0
    margin_initial: float = 0.0
    margin_maintenance: float = 0.0
    description: str = ""
    path: str = ""
    raw: dict = field(default_factory=dict, compare=False)


@dataclass(frozen=True)
class TerminalState:
    connected: bool
    trade_allowed: bool
    build: int | None = None
    company: str = ""
    name: str = ""
    dlls_allowed: bool = False


@dataclass(frozen=True)
class AccountState:
    login: int
    is_demo: bool
    currency: str
    balance: float
    equity: float
    margin: float
    free_margin: float
    leverage: int
    server: str = ""
    company: str = ""
    trade_allowed: bool = False
    trade_expert_allowed: bool = False
    margin_level: float = 0.0
    classification: str = "unknown"  # demo | contest | real | unknown


@dataclass(frozen=True)
class Position:
    ticket: int
    symbol: str
    direction: Direction
    volume: float
    open_price: float
    stop_loss: float | None
    take_profit: float | None
    magic: int = 0
    comment: str = ""


@dataclass(frozen=True)
class Deal:
    deal_id: int
    ticket: int
    symbol: str
    volume: float
    price: float
    commission: float
    swap: float
    profit: float
    ts_utc_ms: int


@dataclass(frozen=True)
class Signal:
    signal_id: str
    strategy_name: str
    strategy_version: str
    symbol: str
    timeframe: Timeframe
    bar_ts_utc_ms: int
    direction: Direction
    entry_reference: float
    stop_loss: float
    take_profit: float


@dataclass(frozen=True)
class OrderIntent:
    """A risk-approved order request. Only the risk engine may create one
    carrying a valid approval token (enforced from Step 6)."""

    signal_id: str
    symbol: str
    direction: Direction
    volume: float
    stop_loss: float
    take_profit: float
    approval_token: str


@dataclass(frozen=True)
class OrderResult:
    accepted: bool
    ticket: int | None = None
    retcode: int | None = None
    message: str = ""
