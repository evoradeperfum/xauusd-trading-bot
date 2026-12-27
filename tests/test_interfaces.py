"""Interface contract tests, including the disabled-execution guarantee."""

import pytest

from xauusd_bot.domain.types import Direction, OrderIntent
from xauusd_bot.execution.base import DisabledExecutionService, ExecutionService
from xauusd_bot.gateway.base import BrokerGateway
from xauusd_bot.market_data.base import HistoricalDataService, MarketDataService
from xauusd_bot.risk.base import RiskDecision, RiskManager
from xauusd_bot.strategy.base import Strategy


def _intent() -> OrderIntent:
    return OrderIntent(
        signal_id="test",
        symbol="XAUUSD",
        direction=Direction.LONG,
        volume=0.01,
        stop_loss=1.0,
        take_profit=2.0,
        approval_token="test-only",
    )


def test_execution_is_disabled() -> None:
    service = DisabledExecutionService()
    assert isinstance(service, ExecutionService)
    with pytest.raises(NotImplementedError):
        service.place_order(_intent())
    with pytest.raises(NotImplementedError):
        service.modify_position(1, 1.0, 2.0)
    with pytest.raises(NotImplementedError):
        service.close_position(1)


class _FakeGateway:
    """Minimal read/write-shaped fake proving the protocol is satisfiable
    without MT5. Write methods raise, mirroring Step 1 safety."""

    def connect(self): ...
    def disconnect(self): ...
    def account(self): ...
    def discover_symbols(self, pattern): ...
    def symbol_spec(self, symbol): ...
    def tick(self, symbol): ...
    def bars(self, symbol, timeframe, start_utc_ms, end_utc_ms): ...
    def ticks(self, symbol, start_utc_ms, end_utc_ms): ...
    def positions(self): ...
    def history_deals(self, start_utc_ms, end_utc_ms): ...
    def place_order(self, intent): raise NotImplementedError
    def modify_position(self, ticket, stop_loss, take_profit): raise NotImplementedError
    def close_position(self, ticket): raise NotImplementedError


def test_fake_gateway_satisfies_protocol() -> None:
    assert isinstance(_FakeGateway(), BrokerGateway)


def test_protocols_are_runtime_checkable() -> None:
    for protocol in (MarketDataService, HistoricalDataService, Strategy, RiskManager):
        assert isinstance(object(), protocol) is False


def test_risk_decision_defaults() -> None:
    decision = RiskDecision(approved=False, code="R-07", reason="spread")
    assert decision.intent is None


def test_metatrader5_imported_only_by_adapter() -> None:
    """Step 2: only gateway/mt5_adapter.py may import MetaTrader5 (lazily)."""
    import pathlib

    src = pathlib.Path(__file__).resolve().parents[1] / "src"
    importers = sorted(
        str(p.relative_to(src))
        for p in src.rglob("*.py")
        if "import MetaTrader5" in p.read_text(encoding="utf-8")
        or "from MetaTrader5" in p.read_text(encoding="utf-8")
    )
    assert importers == ["xauusd_bot/gateway/mt5_adapter.py"]
