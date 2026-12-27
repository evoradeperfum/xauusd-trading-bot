"""Windows remote agent (Stage 3): identity, pairing, transport, heartbeat,
signed-command verification. Safe commands only; trading disabled."""

from xauusd_bot.remote_agent.agent import RemoteAgent
from xauusd_bot.remote_agent.config import AgentConfig

__all__ = ["AgentConfig", "RemoteAgent"]
