"""Read-only MT5 adapter (Implementation Step 2).

Wraps the official ``MetaTrader5`` package (Windows only). This is the ONLY
module that may import it, and the import is lazy so the package and tests
run without MT5 installed. The MT5 module can be injected for mocked tests.

READ-ONLY SAFETY: no order placement, modification, or closing is
implemented. Write methods raise ``NotImplementedError``. No credentials are
accepted or logged; terminal login is manual.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from typing import Any

from xauusd_bot.config.models import AppConfig
from xauusd_bot.domain.errors import (
    GatewayError,
    NotConnectedError,
    SpecInvalidError,
    SymbolNotFoundError,
    WrongAccountError,
)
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
from xauusd_bot.gateway.validation import all_passed, failed, validate_account, validate_symbol
from xauusd_bot.logging_.setup import get_logger

log = get_logger("gateway.mt5")

_READ_ONLY = (
    "Read-only adapter: order placement/modification/closing is not "
    "implemented and requires separate approval (demo step)."
)

# ENUM_ACCOUNT_TRADE_MODE values (MQL5 reference)
_TRADE_MODE_CLASSIFICATION = {0: "demo", 1: "contest", 2: "real"}


def mask_login(login: int | str) -> str:
    text = str(login)
    if len(text) <= 4:
        return "***"
    return f"{text[:2]}***{text[-2:]}"


def _load_mt5() -> Any:
    try:
        import MetaTrader5 as mt5  # noqa: N813 - official package name
    except ImportError as exc:
        raise GatewayError(
            "MetaTrader5 package is not installed. It is Windows-only: "
            "install requirements-windows.txt on the Windows PC with MT5."
        ) from exc
    return mt5


class ReadOnlyMT5Gateway:
    """BrokerGateway implementation exposing approved read-only operations."""

    def __init__(
        self,
        config: AppConfig,
        mt5_module: Any | None = None,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self._config = config
        self._mt5 = mt5_module
        self._sleep = sleep
        self._connected = False

    # -- connection -----------------------------------------------------
    def _module(self) -> Any:
        if self._mt5 is None:
            self._mt5 = _load_mt5()
        return self._mt5

    def _last_error(self) -> tuple[int | None, str]:
        try:
            code, message = self._module().last_error()
            return int(code), str(message)
        except Exception:  # pragma: no cover - defensive
            return None, "unknown error"

    def connect(self) -> TerminalState:
        """Initialise with bounded retries (never an infinite loop)."""
        mt5 = self._module()
        attempts = 1 + self._config.mt5.reconnect_attempts
        last_message = ""
        for attempt in range(1, attempts + 1):
            kwargs: dict[str, Any] = {"timeout": self._config.mt5.initialize_timeout_ms}
            if self._config.mt5.terminal_path is not None:
                kwargs["path"] = str(self._config.mt5.terminal_path)
            try:
                ok = mt5.initialize(**kwargs)
            except TypeError:
                # Older package without timeout/path kwargs.
                ok = mt5.initialize()
            if ok:
                state = self.terminal_state()
                if not state.connected:
                    self.disconnect()
                    raise NotConnectedError(
                        "MT5 initialised but terminal reports not connected to the trade server."
                    )
                self._connected = True
                log.info("mt5_connected", extra={"fields": {"attempt": attempt}})
                return state
            code, last_message = self._last_error()
            log.warning(
                "mt5_initialize_failed",
                extra={"fields": {"attempt": attempt, "attempts": attempts, "code": code}},
            )
            if attempt < attempts:
                self._sleep(self._config.mt5.reconnect_backoff_seconds * attempt)
        raise NotConnectedError(
            f"MT5 initialize failed after {attempts} attempt(s): {last_message}"
        )

    def disconnect(self) -> None:
        if self._mt5 is not None:
            try:
                self._mt5.shutdown()
            finally:
                self._connected = False
        log.info("mt5_disconnected")

    def terminal_state(self) -> TerminalState:
        info = self._module().terminal_info()
        if info is None:
            code, message = self._last_error()
            raise NotConnectedError(f"terminal_info() returned None: {message}", broker_code=code)
        return TerminalState(
            connected=bool(getattr(info, "connected", False)),
            trade_allowed=bool(getattr(info, "trade_allowed", False)),
            build=getattr(info, "build", None),
            company=str(getattr(info, "company", "") or ""),
            name=str(getattr(info, "name", "") or ""),
            dlls_allowed=bool(getattr(info, "dlls_allowed", False)),
        )

    def _require_connected(self) -> None:
        if not self._connected:
            raise NotConnectedError("Gateway is not connected; call connect() first.")

    # -- account ----------------------------------------------------------
    def account(self) -> AccountState:
        self._require_connected()
        info = self._module().account_info()
        if info is None:
            code, message = self._last_error()
            raise NotConnectedError(f"account_info() returned None: {message}", broker_code=code)
        classification = _TRADE_MODE_CLASSIFICATION.get(
            int(getattr(info, "trade_mode", -1)), "unknown"
        )
        account = AccountState(
            login=int(info.login),
            is_demo=classification == "demo",
            currency=str(info.currency),
            balance=float(info.balance),
            equity=float(info.equity),
            margin=float(info.margin),
            free_margin=float(info.margin_free),
            leverage=int(info.leverage),
            server=str(getattr(info, "server", "") or ""),
            company=str(getattr(info, "company", "") or ""),
            trade_allowed=bool(getattr(info, "trade_allowed", False)),
            trade_expert_allowed=bool(getattr(info, "trade_expert", False)),
            margin_level=float(getattr(info, "margin_level", 0.0) or 0.0),
            classification=classification,
        )
        expected = self._config.account.expected_login
        if expected is not None and account.login != expected:
            raise WrongAccountError(
                f"Connected account {mask_login(account.login)} does not match "
                f"configured expected login {mask_login(expected)}."
            )
        if self._config.account.expect_demo and classification != "demo":
            raise WrongAccountError(
                f"Account {mask_login(account.login)} is classified "
                f"'{classification}', not demo. Connection rejected (fail closed)."
            )
        checks = validate_account(account, expect_demo=self._config.account.expect_demo)
        if not all_passed(checks):
            reasons = "; ".join(f"{c.name}: {c.detail}" for c in failed(checks))
            raise WrongAccountError(f"Account validation failed: {reasons}")
        log.info(
            "account_validated",
            extra={
                "fields": {
                    "login": mask_login(account.login),
                    "classification": classification,
                    "server": account.server,
                    "currency": account.currency,
                }
            },
        )
        return account

    # -- symbols ----------------------------------------------------------
    def discover_symbols(self, pattern: str) -> list[SymbolRef]:
        self._require_connected()
        symbols = self._module().symbols_get(pattern) or ()
        return [
            SymbolRef(
                name=str(s.name),
                description=str(getattr(s, "description", "") or ""),
                path=str(getattr(s, "path", "") or ""),
            )
            for s in symbols
        ]

    def gold_candidates(self) -> list[SymbolRef]:
        """Symbols containing XAU or GOLD — reported, never auto-substituted."""
        seen: dict[str, SymbolRef] = {}
        for pattern in ("*XAU*", "*GOLD*"):
            for ref in self.discover_symbols(pattern):
                seen[ref.name] = ref
        return sorted(seen.values(), key=lambda r: r.name)

    def symbol_spec(self, symbol: str) -> SymbolSpec:
        self._require_connected()
        mt5 = self._module()
        info = mt5.symbol_info(symbol)
        if info is None:
            candidates = [r.name for r in self.gold_candidates()]
            raise SymbolNotFoundError(
                f"Exact symbol {symbol!r} not available on this account. "
                f"Broker symbols containing XAU/GOLD: {candidates or 'none'}. "
                "No substitute was selected automatically."
            )
        if not getattr(info, "visible", False):
            mt5.symbol_select(symbol, True)
            refreshed = mt5.symbol_info(symbol)
            if refreshed is not None:
                info = refreshed
        tick = self.tick(symbol)
        spec = SymbolSpec(
            name=str(info.name),
            digits=int(info.digits),
            point=float(info.point),
            contract_size=float(info.trade_contract_size),
            tick_size=float(info.trade_tick_size),
            tick_value=float(info.trade_tick_value),
            volume_min=float(info.volume_min),
            volume_max=float(info.volume_max),
            volume_step=float(info.volume_step),
            spread_points=int(info.spread),
            spread_float=bool(info.spread_float),
            stops_level_points=int(info.trade_stops_level),
            freeze_level_points=int(info.trade_freeze_level),
            filling_mode=int(info.filling_mode),
            execution_mode=int(info.trade_exemode),
            swap_mode=int(info.swap_mode),
            swap_long=float(info.swap_long),
            swap_short=float(info.swap_short),
            swap_rollover_3days=int(info.swap_rollover3days),
            currency_base=str(getattr(info, "currency_base", "") or ""),
            currency_profit=str(getattr(info, "currency_profit", "") or ""),
            currency_margin=str(getattr(info, "currency_margin", "") or ""),
            trade_mode=int(info.trade_mode),
            retrieved_at_utc_ms=int(time.time() * 1000),
            visible=bool(getattr(info, "visible", False)),
            select=bool(getattr(info, "select", False)),
            bid=tick.bid,
            ask=tick.ask,
            last=tick.last,
            volume_limit=float(getattr(info, "volume_limit", 0.0) or 0.0),
            calc_mode=int(getattr(info, "trade_calc_mode", 0)),
            margin_initial=float(getattr(info, "margin_initial", 0.0) or 0.0),
            margin_maintenance=float(getattr(info, "margin_maintenance", 0.0) or 0.0),
            description=str(getattr(info, "description", "") or ""),
            path=str(getattr(info, "path", "") or ""),
            raw=info._asdict() if hasattr(info, "_asdict") else {},
        )
        checks = validate_symbol(spec, tick)
        if not all_passed(checks):
            reasons = "; ".join(f"{c.name}: {c.detail}" for c in failed(checks))
            raise SpecInvalidError(f"Symbol {symbol!r} specification validation failed: {reasons}")
        return spec

    def tick(self, symbol: str) -> Tick:
        self._require_connected()
        raw = self._module().symbol_info_tick(symbol)
        if raw is None:
            code, message = self._last_error()
            raise SymbolNotFoundError(
                f"No tick for {symbol!r}: {message}", broker_code=code
            )
        # Server time is retained raw; UTC conversion needs the measured
        # offset (Step 3). received time is local UTC epoch ms.
        return Tick(
            symbol=symbol,
            ts_utc_ms=int(time.time() * 1000),
            ts_server_raw=int(getattr(raw, "time_msc", 0) or int(raw.time) * 1000),
            bid=float(raw.bid),
            ask=float(raw.ask),
            last=float(getattr(raw, "last", 0.0) or 0.0),
        )

    # -- read-only history/positions (interface completeness) -------------
    # Server-time offset (server - UTC) in ms, measured by the collector
    # from a live tick; None means timestamps stay unconverted (flagged).
    server_offset_ms: int | None = None

    def _to_utc_ms(self, server_ms: int) -> int:
        if self.server_offset_ms is None:
            return server_ms
        return server_ms - self.server_offset_ms

    def bars(self, symbol: str, timeframe: Timeframe, start_utc_ms: int, end_utc_ms: int) -> list[Bar]:
        """Read-only historical bars via copy_rates_range (bounded by caller)."""
        self._require_connected()
        mt5 = self._module()
        tf_const = getattr(mt5, f"TIMEFRAME_{timeframe.value}")
        offset = self.server_offset_ms or 0
        from datetime import datetime, timezone
        start = datetime.fromtimestamp((start_utc_ms + offset) / 1000, tz=timezone.utc)
        end = datetime.fromtimestamp((end_utc_ms + offset) / 1000, tz=timezone.utc)
        rates = mt5.copy_rates_range(symbol, tf_const, start, end)
        if rates is None:
            code, message = self._last_error()
            raise GatewayError(f"copy_rates_range failed for {symbol}: {message}", broker_code=code)
        bars: list[Bar] = []
        for row in rates:
            server_ms = int(row["time"]) * 1000
            bars.append(Bar(
                symbol=symbol, timeframe=timeframe,
                ts_utc_ms=self._to_utc_ms(server_ms), ts_server_raw=server_ms,
                open=float(row["open"]), high=float(row["high"]),
                low=float(row["low"]), close=float(row["close"]),
                tick_volume=int(row["tick_volume"]),
                spread_points=int(row["spread"]),
                real_volume=int(row["real_volume"]),
            ))
        return bars

    def ticks(self, symbol: str, start_utc_ms: int, end_utc_ms: int) -> list[Tick]:
        """Read-only historical ticks via copy_ticks_range where available."""
        self._require_connected()
        mt5 = self._module()
        offset = self.server_offset_ms or 0
        from datetime import datetime, timezone
        start = datetime.fromtimestamp((start_utc_ms + offset) / 1000, tz=timezone.utc)
        end = datetime.fromtimestamp((end_utc_ms + offset) / 1000, tz=timezone.utc)
        raw = mt5.copy_ticks_range(symbol, start, end, getattr(mt5, "COPY_TICKS_ALL", 0))
        if raw is None:
            code, message = self._last_error()
            raise GatewayError(f"copy_ticks_range failed for {symbol}: {message}", broker_code=code)
        ticks: list[Tick] = []
        for row in raw:
            server_ms = int(row["time_msc"]) if int(row["time_msc"]) else int(row["time"]) * 1000
            ticks.append(Tick(
                symbol=symbol, ts_utc_ms=self._to_utc_ms(server_ms),
                ts_server_raw=server_ms, bid=float(row["bid"]), ask=float(row["ask"]),
                last=float(row["last"]), volume=float(row["volume"]),
                flags=int(row["flags"]),
            ))
        return ticks

    def positions(self) -> list[Position]:
        self._require_connected()
        raw_positions = self._module().positions_get() or ()
        from xauusd_bot.domain.types import Direction

        return [
            Position(
                ticket=int(p.ticket),
                symbol=str(p.symbol),
                direction=Direction.LONG if int(p.type) == 0 else Direction.SHORT,
                volume=float(p.volume),
                open_price=float(p.price_open),
                stop_loss=float(p.sl) or None,
                take_profit=float(p.tp) or None,
                magic=int(getattr(p, "magic", 0)),
                comment=str(getattr(p, "comment", "") or ""),
            )
            for p in raw_positions
        ]

    def history_deals(self, start_utc_ms: int, end_utc_ms: int) -> list[Deal]:
        raise NotImplementedError("Deal history collection is a later step.")

    # -- write side: permanently disabled in this adapter -----------------
    def place_order(self, intent: OrderIntent) -> OrderResult:
        raise NotImplementedError(_READ_ONLY)

    def modify_position(self, ticket: int, stop_loss: float, take_profit: float) -> OrderResult:
        raise NotImplementedError(_READ_ONLY)

    def close_position(self, ticket: int) -> OrderResult:
        raise NotImplementedError(_READ_ONLY)
