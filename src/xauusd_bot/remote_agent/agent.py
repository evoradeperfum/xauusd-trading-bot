"""Remote agent lifecycle + safe command processing (Stage 3).

Status is read through the existing BrokerGateway abstraction only; the
agent never creates a second MT5 integration, never accepts broker
passwords, and never reports MT5 connected without verification.
"""
from __future__ import annotations

import time
from collections.abc import Callable
from typing import Any

from xauusd_bot.gateway.base import BrokerGateway
from xauusd_bot.gateway.mt5_adapter import mask_login
from xauusd_bot.logging_.setup import get_logger
from xauusd_bot.remote_agent.commands import CommandResult, CommandStore, CommandVerifier
from xauusd_bot.remote_agent.config import AgentConfig
from xauusd_bot.remote_agent.heartbeat import AgentStatus, HeartbeatService
from xauusd_bot.remote_agent.identity import EngineIdentity, IdentityStore
from xauusd_bot.remote_agent.keystore import KeyStore
from xauusd_bot.remote_agent.transport import Transport, TransportError, connect_with_backoff

log = get_logger("remote_agent")


class RemoteAgent:
    def __init__(
        self,
        config: AgentConfig,
        transport: Transport,
        gateway: BrokerGateway | None = None,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self._config = config
        self._transport = transport
        self._gateway = gateway
        self._sleep = sleep
        self._keystore = KeyStore(config.state_dir)
        self._identity_store = IdentityStore(config.state_dir, self._keystore)
        self.identity: EngineIdentity
        self.identity, self._keys = self._identity_store.load_or_create()
        self._store = CommandStore(config.state_dir / "commands.sqlite")
        self._verifier = CommandVerifier(
            self.identity.engine_id,
            config.control_plane_public_key_b64,
            self._store,
            max_age_seconds=config.command_max_age_seconds,
        )
        self._heartbeat = HeartbeatService(
            config.heartbeat_interval_seconds, config.missed_heartbeats_offline)
        self.status = AgentStatus()
        self._stop = False
        self.revoked = False

    # -- status -----------------------------------------------------------
    def refresh_status(self) -> AgentStatus:
        self.status.transport_connected = self._transport.connected
        self.status.engine_healthy = self.status.agent_running
        self.status.trading_permission = "disabled"
        self.status.last_heartbeat_at = self._heartbeat.last_sent_at
        self.status.missed_heartbeats = self._heartbeat.missed()
        # MT5/account states only from actual gateway verification.
        self.status.mt5_connected = False
        self.status.account_validated = False
        if self._gateway is not None:
            try:
                terminal = self._gateway.connect() if hasattr(self._gateway, "connect") else None
                self.status.mt5_connected = bool(getattr(terminal, "connected", False))
                if self.status.mt5_connected:
                    account = self._gateway.account()  # demo-only validation inside
                    self.status.account_validated = bool(account.is_demo)
            except Exception as exc:  # fail closed, report honestly
                log.warning("mt5_status_unavailable",
                            extra={"fields": {"error": type(exc).__name__}})
                self.status.mt5_connected = False
                self.status.account_validated = False
        return self.status

    def status_payload(self) -> dict:
        return {
            "engine_id": self.identity.engine_id,
            "fingerprint": self.identity.fingerprint,
            "status": self.refresh_status().to_dict(),
            "timestamp": time.time(),
        }

    # -- commands -----------------------------------------------------------
    def handle_command(self, command: Any) -> CommandResult:
        if self.revoked:
            return CommandResult(False, "engine_revoked", "engine identity revoked")
        result = self._verifier.verify(command)
        if not result.accepted:
            log.warning("command_rejected",
                        extra={"fields": {"code": result.code,
                                          "type": command.get("type") if isinstance(command, dict) else None}})
            return result
        cmd_type = command["type"]
        if cmd_type == "PING":
            data: dict = {"pong": True, "timestamp": time.time()}
        elif cmd_type == "GET_ENGINE_STATUS":
            data = self.status_payload()
        elif cmd_type == "GET_MT5_STATUS":
            status = self.refresh_status()
            data = {"mt5_connected": status.mt5_connected,
                    "account_validated": status.account_validated}
        elif cmd_type == "GET_ACCOUNT_STATUS":
            data = self._account_status()
        elif cmd_type == "REQUEST_SHUTDOWN":
            self.request_stop()
            data = {"shutting_down": True}
        else:  # pragma: no cover - verifier already restricts types
            return CommandResult(False, "unauthorized_command_type", cmd_type)
        log.info("command_executed", extra={"fields": {"type": cmd_type}})
        return CommandResult(True, "ok", data=data)

    def _account_status(self) -> dict:
        if self._gateway is None:
            return {"available": False, "reason": "mt5_not_connected"}
        try:
            account = self._gateway.account()
        except Exception as exc:
            return {"available": False, "reason": type(exc).__name__}
        return {
            "available": True,
            "login_masked": mask_login(account.login),
            "classification": account.classification,
            "server": account.server,
            "currency": account.currency,
            "balance": account.balance,
            "equity": account.equity,
            "free_margin": account.free_margin,
        }

    # -- lifecycle -----------------------------------------------------------
    def request_stop(self) -> None:
        self._stop = True

    def revoke(self) -> None:
        self.revoked = True
        self._identity_store.revoke()
        self.request_stop()
        log.warning("engine_revoked")

    def run(self, duration_seconds: float | None = None) -> int:
        self.status.agent_running = True
        deadline = None if duration_seconds is None else time.monotonic() + duration_seconds
        try:
            connect_with_backoff(
                self._transport,
                self._config.reconnect_max_attempts,
                self._config.reconnect_base_delay_seconds,
                self._config.reconnect_max_delay_seconds,
                sleep=self._sleep,
            )
        except TransportError as exc:
            log.error("transport_connect_failed", extra={"fields": {"error": str(exc)}})
            self.status.agent_running = False
            return 2
        channel = f"engine:{self.identity.engine_id}:commands"
        self._transport.subscribe(channel, lambda _name, payload: self._on_message(payload))
        log.info("agent_started", extra={"fields": {"engine_id": self.identity.engine_id,
                                                    "key_backend": self._keystore.backend}})
        try:
            while not self._stop:
                if deadline is not None and time.monotonic() >= deadline:
                    break
                if not self._transport.connected:
                    self.status.reconnecting = True
                    try:
                        connect_with_backoff(
                            self._transport,
                            self._config.reconnect_max_attempts,
                            self._config.reconnect_base_delay_seconds,
                            self._config.reconnect_max_delay_seconds,
                            sleep=self._sleep,
                        )
                        self.status.reconnecting = False
                    except TransportError:
                        break
                if self._heartbeat.due():
                    self._publish_heartbeat()
                self._sleep(0.05)
        finally:
            self.status.agent_running = False
            self._transport.disconnect()
            log.info("agent_stopped")
        return 0

    def _publish_heartbeat(self) -> None:
        self._heartbeat.mark_sent()
        try:
            self._transport.publish(
                f"engine:{self.identity.engine_id}:events",
                "engine.heartbeat",
                self.status_payload(),
            )
            self._heartbeat.mark_ack()
        except TransportError:
            log.warning("heartbeat_publish_failed")

    def _on_message(self, payload: dict) -> None:
        result = self.handle_command(payload)
        try:
            self._transport.publish(
                f"engine:{self.identity.engine_id}:events",
                "command.result",
                {"command_id": payload.get("command_id"), "accepted": result.accepted,
                 "code": result.code, "detail": result.detail, "data": result.data},
            )
        except TransportError:
            log.warning("command_result_publish_failed")
