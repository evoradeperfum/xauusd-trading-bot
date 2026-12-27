"""Agent entry point: python -m xauusd_bot.remote_agent [--status-only]"""
from __future__ import annotations

import argparse
import json

from xauusd_bot.config.loader import load_config
from xauusd_bot.logging_.setup import setup_logging
from xauusd_bot.remote_agent.agent import RemoteAgent
from xauusd_bot.remote_agent.config import AgentConfig
from xauusd_bot.remote_agent.transport import AblyTransport


def build_agent(agent_config: AgentConfig | None = None) -> RemoteAgent:
    cfg = agent_config or AgentConfig()
    # No token issuer in Stage 3: transport refuses to connect rather than
    # fabricating success. Stage 4 supplies the backend token endpoint.
    transport = AblyTransport(engine_id="pending", token_fetcher=None)
    agent = RemoteAgent(cfg, transport)
    transport._engine_id = agent.identity.engine_id
    return agent


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="xauusd-remote-agent")
    parser.add_argument("--status-only", action="store_true",
                        help="Print identity/status JSON and exit (no connection)")
    parser.add_argument("--duration-seconds", type=float, default=None)
    args = parser.parse_args(argv)
    setup_logging(load_config().logging)
    agent = build_agent()
    if args.status_only:
        print(json.dumps({
            "engine_id": agent.identity.engine_id,
            "fingerprint": agent.identity.fingerprint,
            "encryption_public_key": agent.identity.encryption_public_key_b64,
            "signing_public_key": agent.identity.signing_public_key_b64,
            "status": agent.status_payload()["status"],
        }, indent=2))
        return 0
    return agent.run(duration_seconds=args.duration_seconds)


if __name__ == "__main__":
    raise SystemExit(main())
