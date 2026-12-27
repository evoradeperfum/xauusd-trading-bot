"""Signed command verification: signature, expiry, replay, idempotency.

Only explicitly allowed Stage 3 command types execute — even a correctly
signed BUY/PLACE_ORDER/ENABLE_TRADING is rejected. Processed command IDs
and nonces persist in SQLite so duplicates are rejected after restart.
"""
from __future__ import annotations

import base64
import json
import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

ALLOWED_COMMANDS = frozenset({
    "PING", "GET_ENGINE_STATUS", "GET_MT5_STATUS", "GET_ACCOUNT_STATUS",
    "REQUEST_SHUTDOWN",
})
FORBIDDEN_COMMANDS = frozenset({
    "BUY", "SELL", "PLACE_ORDER", "MODIFY_ORDER", "CLOSE_POSITION",
    "MODIFY_POSITION", "CHANGE_ACCOUNT", "ENABLE_TRADING",
})


def canonical_command_bytes(command: dict) -> bytes:
    body = {k: command[k] for k in
            ("command_id", "engine_id", "type", "payload", "issued_at", "expires_at", "nonce")}
    return json.dumps(body, sort_keys=True, separators=(",", ":")).encode()


@dataclass(frozen=True)
class CommandResult:
    accepted: bool
    code: str
    detail: str = ""
    data: dict | None = None


class CommandStore:
    """SQLite persistence for processed IDs/nonces (restart-safe)."""

    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self._db = sqlite3.connect(str(path))
        self._db.execute(
            "CREATE TABLE IF NOT EXISTS processed_commands "
            "(command_id TEXT PRIMARY KEY, nonce TEXT UNIQUE, processed_at REAL)")
        self._db.commit()

    def seen_command(self, command_id: str) -> bool:
        row = self._db.execute(
            "SELECT 1 FROM processed_commands WHERE command_id=?", (command_id,)).fetchone()
        return row is not None

    def seen_nonce(self, nonce: str) -> bool:
        row = self._db.execute(
            "SELECT 1 FROM processed_commands WHERE nonce=?", (nonce,)).fetchone()
        return row is not None

    def record(self, command_id: str, nonce: str) -> None:
        self._db.execute(
            "INSERT INTO processed_commands VALUES (?,?,?)",
            (command_id, nonce, time.time()))
        self._db.commit()

    def close(self) -> None:
        self._db.close()


class CommandVerifier:
    def __init__(
        self,
        engine_id: str,
        control_plane_public_key_b64: str | None,
        store: CommandStore,
        max_age_seconds: int = 30,
    ) -> None:
        self._engine_id = engine_id
        self._public_key = (
            Ed25519PublicKey.from_public_bytes(base64.b64decode(control_plane_public_key_b64))
            if control_plane_public_key_b64 else None
        )
        self._store = store
        self._max_age = max_age_seconds

    def verify(self, command: Any, now: float | None = None) -> CommandResult:
        now = now or time.time()
        if not isinstance(command, dict):
            return CommandResult(False, "invalid_schema", "command must be an object")
        required = ("command_id", "engine_id", "type", "payload",
                    "issued_at", "expires_at", "nonce", "signature")
        if any(k not in command for k in required) or not isinstance(command["payload"], dict):
            return CommandResult(False, "invalid_schema", "missing or malformed fields")
        if command["engine_id"] != self._engine_id:
            return CommandResult(False, "wrong_engine", "command addressed to another engine")
        cmd_type = str(command["type"])
        if cmd_type in FORBIDDEN_COMMANDS or cmd_type not in ALLOWED_COMMANDS:
            return CommandResult(False, "unauthorized_command_type",
                                 f"{cmd_type} is not allowed in Stage 3")
        if not (isinstance(command["issued_at"], (int, float))
                and isinstance(command["expires_at"], (int, float))):
            return CommandResult(False, "invalid_schema", "timestamps must be numbers")
        if now > float(command["expires_at"]):
            return CommandResult(False, "expired_command", "command expiry has passed")
        if float(command["expires_at"]) - float(command["issued_at"]) > self._max_age:
            return CommandResult(False, "expiry_window_too_long",
                                 f"max age {self._max_age}s")
        if self._public_key is None:
            return CommandResult(False, "no_trust_anchor",
                                 "control-plane public key not configured; failing closed")
        try:
            signature = base64.b64decode(str(command["signature"]), validate=True)
            self._public_key.verify(signature, canonical_command_bytes(command))
        except (InvalidSignature, ValueError):
            return CommandResult(False, "invalid_signature", "signature verification failed")
        if self._store.seen_command(str(command["command_id"])):
            return CommandResult(False, "duplicate_command", "command already processed")
        if self._store.seen_nonce(str(command["nonce"])):
            return CommandResult(False, "replayed_nonce", "nonce already used")
        self._store.record(str(command["command_id"]), str(command["nonce"]))
        return CommandResult(True, "ok")
