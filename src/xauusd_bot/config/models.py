"""Typed configuration schema (phase2-architecture/08, section 2).

Unknown keys are an error. No broker specifications and no risk parameters
live here in Step 1: specs are retrieved from MT5 (Step 2) and risk values
are approved separately (decision D2).
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class _Section(BaseModel):
    model_config = ConfigDict(extra="forbid")


class AccountConfig(_Section):
    expected_login: int | None = Field(default=None, gt=0)
    expect_demo: bool = True


class SymbolConfig(_Section):
    name: str | None = Field(default=None, min_length=1)
    discovery_pattern: str = Field(default="*XAUUSD*", min_length=1)


class DataConfig(_Section):
    directory: Path = Path("data")
    poll_interval_ms: int = Field(default=500, ge=50, le=60_000)
    stale_tick_threshold_ms: int = Field(default=5_000, ge=100, le=300_000)


class AppSection(_Section):
    heartbeat_file: Path = Path("data/heartbeat.json")
    stop_file: Path = Path("STOP")


class LoggingConfig(_Section):
    level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    directory: Path = Path("logs")
    max_bytes: int = Field(default=10 * 1024 * 1024, ge=1024)
    backup_count: int = Field(default=5, ge=0, le=100)
    console: bool = True


class MT5Config(_Section):
    terminal_path: Path | None = None
    initialize_timeout_ms: int = Field(default=60_000, ge=1_000, le=300_000)
    reconnect_attempts: int = Field(default=3, ge=0, le=10)
    reconnect_backoff_seconds: float = Field(default=2.0, ge=0.0, le=60.0)


class AppConfig(_Section):
    account: AccountConfig = AccountConfig()
    symbol: SymbolConfig = SymbolConfig()
    data: DataConfig = DataConfig()
    app: AppSection = AppSection()
    logging: LoggingConfig = LoggingConfig()
    mt5: MT5Config = MT5Config()
