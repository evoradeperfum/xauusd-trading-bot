"""Transport abstraction + Ably adapter (outbound only, token auth).

No Ably root API key ever lives in the agent: short-lived restricted
tokens are fetched from the trusted backend token issuer (Stage 4).
Without a token issuer / credentials the adapter refuses to connect —
it never fabricates a successful connection.
"""
from __future__ import annotations

import json
import random
import time
from collections.abc import Callable
from typing import Any, Protocol, runtime_checkable

from xauusd_bot.logging_.setup import get_logger

log = get_logger("remote_agent.transport")


class TransportError(Exception):
    pass


@runtime_checkable
class Transport(Protocol):
    @property
    def connected(self) -> bool: ...
    def connect(self) -> None: ...
    def disconnect(self) -> None: ...
    def publish(self, channel: str, name: str, payload: dict) -> None: ...
    def subscribe(self, channel: str, handler: Callable[[str, dict], None]) -> None: ...


def backoff_delay(attempt: int, base: float, maximum: float, jitter: float = 0.2) -> float:
    delay = min(maximum, base * (2 ** max(0, attempt - 1)))
    return delay * (1.0 + random.uniform(-jitter, jitter))


class MockTransport:
    """In-memory transport for tests; can simulate drops."""

    def __init__(self) -> None:
        self._connected = False
        self.published: list[tuple[str, str, dict]] = []
        self._handlers: dict[str, Callable[[str, dict], None]] = {}
        self.fail_next_connects = 0

    @property
    def connected(self) -> bool:
        return self._connected

    def connect(self) -> None:
        if self.fail_next_connects > 0:
            self.fail_next_connects -= 1
            raise TransportError("mock connect failure")
        self._connected = True

    def disconnect(self) -> None:
        self._connected = False

    def simulate_drop(self) -> None:
        self._connected = False

    def publish(self, channel: str, name: str, payload: dict) -> None:
        if not self._connected:
            raise TransportError("transport not connected")
        self.published.append((channel, name, payload))

    def subscribe(self, channel: str, handler: Callable[[str, dict], None]) -> None:
        self._handlers[channel] = handler

    def deliver(self, channel: str, name: str, payload: dict) -> None:
        handler = self._handlers.get(channel)
        if handler is not None:
            handler(name, payload)


class AblyTransport:
    """Ably adapter using the official `ably` Python SDK (lazy import).

    Auth: token callback fetching a short-lived, engine-scoped token from
    the backend issuer. Channels are engine-specific:
    `engine:{engine_id}:events` (publish) / `engine:{engine_id}:commands`
    (subscribe). Channel messages are never trusted without the signed
    command verification layer.
    """

    def __init__(
        self,
        engine_id: str,
        token_fetcher: Callable[[], str] | None = None,
        client_factory: Callable[..., Any] | None = None,
    ) -> None:
        self._engine_id = engine_id
        self._token_fetcher = token_fetcher
        self._client_factory = client_factory
        self._client: Any = None
        self._connected = False

    @property
    def connected(self) -> bool:
        return self._connected

    @property
    def events_channel(self) -> str:
        return f"engine:{self._engine_id}:events"

    @property
    def commands_channel(self) -> str:
        return f"engine:{self._engine_id}:commands"

    def connect(self) -> None:
        if self._token_fetcher is None:
            raise TransportError(
                "No backend token issuer configured; Ably connection not attempted. "
                "Stage 4 provides the token endpoint. No root API key is embedded."
            )
        factory = self._client_factory or self._default_factory
        self._client = factory(auth_callback=lambda _params: self._token_fetcher())
        self._connected = True
        log.info("ably_connected", extra={"fields": {"engine_id": self._engine_id}})

    def _default_factory(self, auth_callback: Callable) -> Any:  # pragma: no cover - needs ably+creds
        try:
            from ably import AblyRealtime
        except ImportError as exc:
            raise TransportError(
                "ably package not installed; install requirements-agent.txt on the VPS"
            ) from exc
        return AblyRealtime(auth_callback=auth_callback, client_id=self._engine_id)

    def disconnect(self) -> None:
        if self._client is not None:
            close = getattr(self._client, "close", None)
            if callable(close):
                close()
        self._client = None
        self._connected = False

    def publish(self, channel: str, name: str, payload: dict) -> None:
        if not self._connected or self._client is None:
            raise TransportError("transport not connected")
        self._client.channels.get(channel).publish(name, json.dumps(payload))

    def subscribe(self, channel: str, handler: Callable[[str, dict], None]) -> None:
        if self._client is None:
            raise TransportError("transport not connected")

        def _on_message(message: Any) -> None:
            try:
                payload = json.loads(message.data) if isinstance(message.data, str) else message.data
                if isinstance(payload, dict):
                    handler(str(message.name), payload)
            except (ValueError, TypeError):
                log.warning("transport_message_invalid", extra={"fields": {"channel": channel}})

        self._client.channels.get(channel).subscribe(_on_message)


def connect_with_backoff(
    transport: Transport,
    max_attempts: int,
    base_delay: float,
    max_delay: float,
    sleep: Callable[[float], None] = time.sleep,
) -> int:
    """Bounded reconnection. Returns attempts used; raises after the cap."""
    attempts = 0
    while True:
        attempts += 1
        try:
            transport.connect()
            return attempts
        except TransportError:
            if attempts > max_attempts:
                raise
            sleep(backoff_delay(attempts, base_delay, max_delay))
