"""Stage 3 remote-agent tests: mocked transport/DPAPI, no MT5/Ably/VPS."""

from __future__ import annotations

import base64
import time
import uuid
from pathlib import Path

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from xauusd_bot.remote_agent.agent import RemoteAgent
from xauusd_bot.remote_agent.commands import canonical_command_bytes
from xauusd_bot.remote_agent.config import AgentConfig
from xauusd_bot.remote_agent.heartbeat import HeartbeatService
from xauusd_bot.remote_agent.identity import IdentityStore
from xauusd_bot.remote_agent.keystore import KeyStore, SecretProtector, generate_keys
from xauusd_bot.remote_agent.pairing import PairingRecord
from xauusd_bot.remote_agent.transport import (
    AblyTransport,
    MockTransport,
    TransportError,
    backoff_delay,
    connect_with_backoff,
)


@pytest.fixture()
def control_key() -> Ed25519PrivateKey:
    return Ed25519PrivateKey.generate()


@pytest.fixture()
def agent(tmp_path: Path, control_key: Ed25519PrivateKey) -> RemoteAgent:
    pub = control_key.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    cfg = AgentConfig(
        state_dir=tmp_path / "agent",
        heartbeat_interval_seconds=1.0,
        reconnect_max_attempts=2,
        reconnect_base_delay_seconds=0.1,
        control_plane_public_key_b64=base64.b64encode(pub).decode(),
    )
    return RemoteAgent(cfg, MockTransport(), sleep=lambda _: None)


def _signed(agent: RemoteAgent, key: Ed25519PrivateKey, cmd_type: str = "PING",
            *, engine_id: str | None = None, expires_in: float = 30,
            nonce: str | None = None, command_id: str | None = None) -> dict:
    now = time.time()
    cmd = {
        "command_id": command_id or str(uuid.uuid4()),
        "engine_id": engine_id or agent.identity.engine_id,
        "type": cmd_type,
        "payload": {},
        "issued_at": now,
        "expires_at": now + expires_in,
        "nonce": nonce or uuid.uuid4().hex,
    }
    cmd["signature"] = base64.b64encode(key.sign(canonical_command_bytes(cmd))).decode()
    return cmd


# identity / keys -----------------------------------------------------------
def test_identity_generation_and_key_separation(tmp_path: Path) -> None:
    store = IdentityStore(tmp_path, KeyStore(tmp_path, SecretProtector(force_fallback=True)))
    identity, keys = store.load_or_create()
    assert identity.engine_id
    assert identity.encryption_public_key_b64 != identity.signing_public_key_b64
    assert type(keys.encryption_private).__name__ == "X25519PrivateKey"
    assert type(keys.signing_private).__name__ == "Ed25519PrivateKey"
    again, _ = store.load_or_create()
    assert again.engine_id == identity.engine_id  # stable identity


def test_dpapi_abstraction_roundtrip_and_rotation(tmp_path: Path) -> None:
    protector = SecretProtector(force_fallback=True)
    assert protector.backend == "dev-file-0600"  # honest non-Windows label
    assert protector.unprotect(protector.protect(b"secret")) == b"secret"
    ks = KeyStore(tmp_path, protector)
    keys, created = ks.load_or_create()
    assert created
    rotated = ks.rotate()
    assert rotated.signing_public_b64 != keys.signing_public_b64
    ks.revoke()
    assert not ks.exists()


def test_generate_keys_separate() -> None:
    keys = generate_keys()
    assert keys.encryption_public_b64 != keys.signing_public_b64


# pairing -------------------------------------------------------------------
def test_pairing_expiry_and_replay() -> None:
    code, record = PairingRecord.create("engine-1", ttl_seconds=60, now=1000.0)
    assert record.redeem(code, now=2000.0) == (False, "pairing_code_expired")
    code2, record2 = PairingRecord.create("engine-1", ttl_seconds=600, now=1000.0)
    assert record2.redeem("wrong", now=1100.0)[0] is False
    assert record2.redeem(code2, now=1100.0) == (True, "paired")
    assert record2.redeem(code2, now=1101.0) == (False, "pairing_code_already_used")
    assert any(a["event"] == "pairing_rejected_replay" for a in record2.audit)


# commands ------------------------------------------------------------------
def test_valid_ping(agent: RemoteAgent, control_key: Ed25519PrivateKey) -> None:
    result = agent.handle_command(_signed(agent, control_key))
    assert result.accepted and result.data["pong"] is True


def test_invalid_signature_rejected(agent: RemoteAgent, control_key: Ed25519PrivateKey) -> None:
    cmd = _signed(agent, Ed25519PrivateKey.generate())  # wrong signer
    assert agent.handle_command(cmd).code == "invalid_signature"


def test_wrong_engine_rejected(agent: RemoteAgent, control_key: Ed25519PrivateKey) -> None:
    cmd = _signed(agent, control_key, engine_id="other-engine")
    assert agent.handle_command(cmd).code == "wrong_engine"


def test_expired_command_rejected(agent: RemoteAgent, control_key: Ed25519PrivateKey) -> None:
    cmd = _signed(agent, control_key, expires_in=-1)
    assert agent.handle_command(cmd).code == "expired_command"


def test_replayed_nonce_and_duplicate_id(agent: RemoteAgent, control_key: Ed25519PrivateKey) -> None:
    first = _signed(agent, control_key, nonce="nonce-1")
    assert agent.handle_command(first).accepted
    dup_id = _signed(agent, control_key, command_id=first["command_id"])
    assert agent.handle_command(dup_id).code == "duplicate_command"
    replay = _signed(agent, control_key, nonce="nonce-1")
    assert agent.handle_command(replay).code == "replayed_nonce"


@pytest.mark.parametrize("cmd_type", ["BUY", "SELL", "PLACE_ORDER", "CLOSE_POSITION",
                                      "ENABLE_TRADING", "CHANGE_ACCOUNT", "WHATEVER"])
def test_unauthorized_command_types_rejected_even_when_signed(
        agent: RemoteAgent, control_key: Ed25519PrivateKey, cmd_type: str) -> None:
    assert agent.handle_command(_signed(agent, control_key, cmd_type)).code == \
        "unauthorized_command_type"


def test_restart_deduplication(tmp_path: Path, control_key: Ed25519PrivateKey) -> None:
    pub = base64.b64encode(control_key.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw)).decode()
    cfg = AgentConfig(state_dir=tmp_path / "a", control_plane_public_key_b64=pub)
    first_agent = RemoteAgent(cfg, MockTransport(), sleep=lambda _: None)
    cmd = _signed(first_agent, control_key)
    assert first_agent.handle_command(cmd).accepted
    restarted = RemoteAgent(cfg, MockTransport(), sleep=lambda _: None)
    assert restarted.identity.engine_id == first_agent.identity.engine_id
    assert restarted.handle_command(cmd).code == "duplicate_command"


def test_no_trust_anchor_fails_closed(tmp_path: Path, control_key: Ed25519PrivateKey) -> None:
    cfg = AgentConfig(state_dir=tmp_path / "a")  # no control-plane key
    agent = RemoteAgent(cfg, MockTransport(), sleep=lambda _: None)
    assert agent.handle_command(_signed(agent, control_key)).code == "no_trust_anchor"


# heartbeat / transport -------------------------------------------------------
def test_heartbeat_lifecycle() -> None:
    hb = HeartbeatService(interval_seconds=10, missed_offline=3)
    assert hb.due(now=100.0)
    hb.mark_sent(now=100.0)
    hb.mark_ack(now=100.0)
    assert not hb.due(now=105.0)
    assert hb.due(now=111.0)
    assert hb.missed(now=145.0) >= 3
    assert hb.is_offline(now=145.0)


def test_transport_disconnection_and_reconnection() -> None:
    transport = MockTransport()
    transport.fail_next_connects = 2
    attempts = connect_with_backoff(transport, 5, 0.1, 1.0, sleep=lambda _: None)
    assert attempts == 3 and transport.connected
    transport.simulate_drop()
    assert not transport.connected
    with pytest.raises(TransportError):
        transport.publish("c", "n", {})
    assert backoff_delay(1, 1.0, 60.0) <= backoff_delay(5, 1.0, 60.0) * 1.5


def test_ably_without_token_issuer_refuses() -> None:
    transport = AblyTransport(engine_id="e1", token_fetcher=None)
    with pytest.raises(TransportError, match="No backend token issuer"):
        transport.connect()
    assert not transport.connected  # never fabricates success


def test_ably_adapter_with_mock_client() -> None:
    published = []

    class FakeChannel:
        def publish(self, name, data): published.append((name, data))
        def subscribe(self, handler): self.handler = handler

    class FakeClient:
        def __init__(self): self.channels = self
        def get(self, name): return FakeChannel()
        def close(self): pass

    transport = AblyTransport("e1", token_fetcher=lambda: "short-lived-token",
                              client_factory=lambda auth_callback: FakeClient())
    transport.connect()
    assert transport.connected
    assert transport.events_channel == "engine:e1:events"
    transport.publish(transport.events_channel, "engine.heartbeat", {"ok": True})
    assert published
    transport.disconnect()
    assert not transport.connected


# agent lifecycle -------------------------------------------------------------
def test_agent_run_heartbeat_and_shutdown(agent: RemoteAgent) -> None:
    transport: MockTransport = agent._transport  # type: ignore[assignment]
    assert agent.run(duration_seconds=0.3) == 0
    assert any(name == "engine.heartbeat" for _, name, _ in transport.published)
    assert agent.status.agent_running is False
    assert agent.status.trading_permission == "disabled"


def test_mt5_unavailable_reported_honestly(agent: RemoteAgent) -> None:
    status = agent.refresh_status()
    assert status.mt5_connected is False
    assert status.account_validated is False
    result = agent.handle_command  # account status without gateway
    assert agent._account_status()["available"] is False
    assert callable(result)


def test_request_shutdown_command(agent: RemoteAgent, control_key: Ed25519PrivateKey) -> None:
    result = agent.handle_command(_signed(agent, control_key, "REQUEST_SHUTDOWN"))
    assert result.accepted and agent._stop is True


def test_revocation_blocks_commands(agent: RemoteAgent, control_key: Ed25519PrivateKey) -> None:
    agent.revoke()
    assert agent.handle_command(_signed(agent, control_key)).code == "engine_revoked"
