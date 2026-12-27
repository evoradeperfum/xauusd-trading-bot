"""Remote agent configuration (Stage 3). No secrets in config files."""
from __future__ import annotations
from pathlib import Path
from pydantic import BaseModel, ConfigDict, Field

class AgentConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")
    state_dir: Path = Path("data/agent")
    heartbeat_interval_seconds: float = Field(default=10.0, ge=1.0, le=300.0)
    connection_timeout_seconds: float = Field(default=30.0, ge=5.0, le=300.0)
    missed_heartbeats_offline: int = Field(default=3, ge=1, le=20)
    reconnect_max_attempts: int = Field(default=10, ge=0, le=100)
    reconnect_base_delay_seconds: float = Field(default=1.0, ge=0.1, le=60.0)
    reconnect_max_delay_seconds: float = Field(default=60.0, ge=1.0, le=600.0)
    pairing_code_ttl_seconds: int = Field(default=600, ge=60, le=3600)
    command_max_age_seconds: int = Field(default=30, ge=5, le=600)
    # Backend token issuer for short-lived Ably tokens (Stage 4 endpoint).
    # Never an Ably root API key.
    token_issuer_url: str | None = None
    control_plane_public_key_b64: str | None = None
    allow_real_readonly: bool = False  # engine-local only; dashboard cannot set
