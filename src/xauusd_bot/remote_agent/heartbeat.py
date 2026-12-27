"""Heartbeat + separate-state health reporting."""
from __future__ import annotations
import time
from dataclasses import asdict, dataclass

@dataclass
class AgentStatus:
    agent_running: bool = False
    transport_connected: bool = False
    engine_healthy: bool = False
    mt5_connected: bool = False
    account_validated: bool = False
    trading_permission: str = "disabled"
    last_heartbeat_at: float | None = None
    missed_heartbeats: int = 0
    reconnecting: bool = False

    def to_dict(self) -> dict:
        return asdict(self)

class HeartbeatService:
    def __init__(self, interval_seconds: float = 10.0, missed_offline: int = 3) -> None:
        self.interval = interval_seconds
        self.missed_offline = missed_offline
        self.last_sent_at: float | None = None
        self.last_ack_at: float | None = None

    def due(self, now: float | None = None) -> bool:
        now = now or time.time()
        return self.last_sent_at is None or (now - self.last_sent_at) >= self.interval

    def mark_sent(self, now: float | None = None) -> None:
        self.last_sent_at = now or time.time()

    def mark_ack(self, now: float | None = None) -> None:
        self.last_ack_at = now or time.time()

    def missed(self, now: float | None = None) -> int:
        if self.last_ack_at is None:
            return 0
        elapsed = (now or time.time()) - self.last_ack_at
        return max(0, int(elapsed // self.interval) - 1)

    def is_offline(self, now: float | None = None) -> bool:
        return self.missed(now) >= self.missed_offline
