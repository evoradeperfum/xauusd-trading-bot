"""Actual MT5 integration — runs only on Windows with MT5 + demo login.
Skipped elsewhere; mocked tests elsewhere never claim broker validation."""
import os
import sys

import pytest

pytestmark = pytest.mark.skipif(
    sys.platform != "win32" or os.environ.get("XAUUSD_MT5_INTEGRATION") != "1",
    reason="Windows MT5 integration only (set XAUUSD_MT5_INTEGRATION=1)")


def test_actual_demo_probe() -> None:
    from xauusd_bot.config.settings import load_config
    from xauusd_bot.gateway.probe import run_probe

    report = run_probe(load_config(None))
    assert report["connection"]["status"] == "connected"
    assert report["account"]["classification"] == "demo"
    assert report["symbol"]["name"] == "XAUUSD"
