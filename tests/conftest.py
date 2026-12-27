"""Shared fixtures. Tests run without MT5 installed or connected."""

from __future__ import annotations

from pathlib import Path

import pytest

from xauusd_bot.config.models import AppConfig


@pytest.fixture()
def config(tmp_path: Path) -> AppConfig:
    cfg = AppConfig()
    cfg.data.directory = tmp_path / "data"
    cfg.app.heartbeat_file = tmp_path / "data" / "heartbeat.json"
    cfg.app.stop_file = tmp_path / "STOP"
    cfg.logging.directory = tmp_path / "logs"
    cfg.logging.console = False
    return cfg
