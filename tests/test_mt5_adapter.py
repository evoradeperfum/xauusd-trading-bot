"""Mocked MT5 tests — no terminal required, no orders possible."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from xauusd_bot.config.models import AppConfig
from xauusd_bot.domain.errors import (
    NotConnectedError,
    SpecInvalidError,
    SymbolNotFoundError,
    WrongAccountError,
)
from xauusd_bot.domain.types import Direction, OrderIntent
from xauusd_bot.gateway.mt5_adapter import ReadOnlyMT5Gateway, mask_login
from xauusd_bot.gateway.probe import run_probe


def _symbol_info(**overrides):
    base = dict(
        name="XAUUSD", visible=True, select=True, digits=2, point=0.01,
        trade_contract_size=100.0, trade_tick_size=0.01, trade_tick_value=1.0,
        volume_min=0.01, volume_max=200.0, volume_step=0.01, volume_limit=0.0,
        spread=25, spread_float=True, trade_stops_level=0, trade_freeze_level=0,
        filling_mode=1, trade_exemode=2, swap_mode=1, swap_long=-5.0,
        swap_short=1.0, swap_rollover3days=3, currency_base="XAU",
        currency_profit="USD", currency_margin="USD", trade_mode=4,
        trade_calc_mode=0, margin_initial=0.0, margin_maintenance=0.0,
        description="Gold vs US Dollar", path="Forex\\XAUUSD",
    )
    base.update(overrides)
    return SimpleNamespace(**base, _asdict=lambda: dict(base))


class FakeMT5:
    """Configurable stand-in for the MetaTrader5 module."""

    def __init__(self, **overrides):
        self.init_ok = overrides.get("init_ok", True)
        self.connected = overrides.get("connected", True)
        self.trade_mode = overrides.get("trade_mode", 0)  # 0 demo, 2 real
        self.symbols = overrides.get("symbols", ["XAUUSD", "EURUSD"])
        self.symbol_overrides = overrides.get("symbol_overrides", {})
        self.tick_bid = overrides.get("tick_bid", 2650.00)
        self.tick_ask = overrides.get("tick_ask", 2650.25)
        self.init_calls = 0
        self.shutdown_calls = 0
        self.order_calls = 0

    def initialize(self, **kwargs):
        self.init_calls += 1
        return self.init_ok

    def shutdown(self):
        self.shutdown_calls += 1

    def last_error(self):
        return (-1, "mock failure")

    def terminal_info(self):
        return SimpleNamespace(
            connected=self.connected, trade_allowed=True, build=4755,
            company="Exness", name="MetaTrader 5", dlls_allowed=False,
        )

    def account_info(self):
        return SimpleNamespace(
            login=12345678, trade_mode=self.trade_mode, currency="USC",
            balance=100000.0, equity=100000.0, margin=0.0, margin_free=100000.0,
            margin_level=0.0, leverage=500, server="Exness-MT5Trial",
            company="Exness", trade_allowed=True, trade_expert=True,
        )

    def symbols_get(self, pattern="*"):
        import fnmatch

        return tuple(
            SimpleNamespace(name=n, description="", path="")
            for n in self.symbols
            if fnmatch.fnmatch(n, pattern)
        )

    def symbol_info(self, symbol):
        if symbol not in self.symbols:
            return None
        return _symbol_info(name=symbol, **self.symbol_overrides)

    def symbol_select(self, symbol, enable=True):
        return True

    def symbol_info_tick(self, symbol):
        if symbol not in self.symbols:
            return None
        return SimpleNamespace(
            time=1_700_000_000, time_msc=1_700_000_000_000,
            bid=self.tick_bid, ask=self.tick_ask, last=0.0,
        )

    def positions_get(self):
        return ()

    # Any order call would be a safety failure; count them.
    def order_send(self, request):  # pragma: no cover
        self.order_calls += 1
        raise AssertionError("order_send must never be called")


def _gateway(config: AppConfig, fake: FakeMT5) -> ReadOnlyMT5Gateway:
    config.mt5.reconnect_attempts = 1
    config.mt5.reconnect_backoff_seconds = 0
    return ReadOnlyMT5Gateway(config, mt5_module=fake, sleep=lambda _: None)


def test_successful_initialization_and_probe(config: AppConfig) -> None:
    config.symbol.name = "XAUUSD"
    fake = FakeMT5()
    report = run_probe(config, gateway=_gateway(config, fake))
    assert report["connection"]["status"] == "ok"
    assert report["account"]["classification"] == "demo"
    assert report["account"]["login_masked"] == "12***78"
    assert "12345678" not in str(report)
    assert report["symbol"]["name"] == "XAUUSD"
    assert report["symbol"]["contract_size"] == 100.0
    assert all(c["passed"] for c in report["validation"])
    assert fake.order_calls == 0
    assert fake.shutdown_calls >= 1


def test_failed_initialization_is_bounded(config: AppConfig) -> None:
    fake = FakeMT5(init_ok=False)
    gw = _gateway(config, fake)
    with pytest.raises(NotConnectedError, match="after 2 attempt"):
        gw.connect()
    assert fake.init_calls == 2  # 1 + 1 retry, never infinite


def test_disconnected_terminal_rejected(config: AppConfig) -> None:
    gw = _gateway(config, FakeMT5(connected=False))
    with pytest.raises(NotConnectedError, match="not connected"):
        gw.connect()


def test_real_account_rejected(config: AppConfig) -> None:
    gw = _gateway(config, FakeMT5(trade_mode=2))
    gw.connect()
    with pytest.raises(WrongAccountError, match="not demo"):
        gw.account()


def test_contest_account_rejected(config: AppConfig) -> None:
    gw = _gateway(config, FakeMT5(trade_mode=1))
    gw.connect()
    with pytest.raises(WrongAccountError):
        gw.account()


def test_missing_xauusd_reports_candidates_without_substituting(config: AppConfig) -> None:
    config.symbol.name = "XAUUSD"
    fake = FakeMT5(symbols=["XAUUSDm", "EURUSD"])
    report = run_probe(config, gateway=_gateway(config, fake))
    assert report["connection"]["status"] == "connected_symbol_missing"
    assert report["symbol"] is None
    assert [c["name"] for c in report["gold_candidates"]] == ["XAUUSDm"]


def test_missing_symbol_raises(config: AppConfig) -> None:
    gw = _gateway(config, FakeMT5(symbols=["EURUSD"]))
    gw.connect()
    with pytest.raises(SymbolNotFoundError, match="No substitute"):
        gw.symbol_spec("XAUUSD")


@pytest.mark.parametrize(
    "overrides",
    [
        {"trade_tick_size": 0.0},
        {"trade_tick_size": -0.01},
        {"volume_step": 0.0},
        {"volume_step": 0.03},  # does not divide volume_min coherently
        {"volume_min": 300.0, "volume_max": 200.0},
        {"trade_contract_size": 0.0},
        {"trade_mode": 0},  # disabled
    ],
)
def test_invalid_specs_rejected(config: AppConfig, overrides: dict) -> None:
    gw = _gateway(config, FakeMT5(symbol_overrides=overrides))
    gw.connect()
    with pytest.raises(SpecInvalidError, match="validation failed"):
        gw.symbol_spec("XAUUSD")


@pytest.mark.parametrize(
    "bid,ask",
    [(0.0, 2650.25), (-1.0, 2650.25), (2650.50, 2650.25), (float("nan"), 2650.25)],
)
def test_invalid_prices_rejected(config: AppConfig, bid: float, ask: float) -> None:
    gw = _gateway(config, FakeMT5(tick_bid=bid, tick_ask=ask))
    gw.connect()
    with pytest.raises(SpecInvalidError):
        gw.symbol_spec("XAUUSD")


def test_successful_spec_validation(config: AppConfig) -> None:
    gw = _gateway(config, FakeMT5())
    gw.connect()
    spec = gw.symbol_spec("XAUUSD")
    assert spec.volume_min == 0.01
    assert spec.tick_size == 0.01
    assert spec.visible is True
    gw.disconnect()


def test_write_methods_raise(config: AppConfig) -> None:
    gw = _gateway(config, FakeMT5())
    intent = OrderIntent(
        signal_id="t", symbol="XAUUSD", direction=Direction.LONG, volume=0.01,
        stop_loss=1.0, take_profit=2.0, approval_token="t",
    )
    with pytest.raises(NotImplementedError, match="Read-only"):
        gw.place_order(intent)
    with pytest.raises(NotImplementedError):
        gw.modify_position(1, 1.0, 2.0)
    with pytest.raises(NotImplementedError):
        gw.close_position(1)


def test_mask_login() -> None:
    assert mask_login(12345678) == "12***78"
    assert mask_login(123) == "***"


def test_probe_failure_report_is_structured(config: AppConfig) -> None:
    config.symbol.name = "XAUUSD"
    report = run_probe(config, gateway=_gateway(config, FakeMT5(init_ok=False)))
    assert report["connection"]["status"] == "failed"
    assert report["errors"]
    assert report["timestamp_utc"]
