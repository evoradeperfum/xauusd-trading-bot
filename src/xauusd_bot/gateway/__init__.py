"""Broker gateway interface and read-only MT5 adapter (Step 2)."""

from xauusd_bot.gateway.base import BrokerGateway
from xauusd_bot.gateway.mt5_adapter import ReadOnlyMT5Gateway, mask_login
from xauusd_bot.gateway.probe import run_probe

__all__ = ["BrokerGateway", "ReadOnlyMT5Gateway", "mask_login", "run_probe"]
