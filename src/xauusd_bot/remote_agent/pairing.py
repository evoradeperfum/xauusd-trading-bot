"""One-time pairing: short-lived, single-use, hashed at rest, audited.

Flow (Stage 4 wires the backend): dashboard creates an engine and shows a
pairing code; the owner enters it on the VPS; agent presents code + public
keys to the backend, which verifies against its hashed record. This module
implements the agent-side state machine and the verification rules so they
are testable now: expiry, single-use, replay rejection, audit events.
The agent never accepts an unauthenticated pairing request and no pairing
secret is hardcoded.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets
import time
from dataclasses import dataclass, field


def generate_pairing_code() -> str:
    return secrets.token_urlsafe(24)


def hash_pairing_code(code: str) -> str:
    return hashlib.sha256(code.encode()).hexdigest()


@dataclass
class PairingRecord:
    code_hash: str
    engine_id: str
    expires_at: float
    used: bool = False
    audit: list[dict] = field(default_factory=list)

    @classmethod
    def create(cls, engine_id: str, ttl_seconds: int, now: float | None = None) -> tuple[str, "PairingRecord"]:
        code = generate_pairing_code()
        record = cls(hash_pairing_code(code), engine_id, (now or time.time()) + ttl_seconds)
        record.audit.append({"event": "pairing_created", "engine_id": engine_id})
        return code, record

    def redeem(self, code: str, now: float | None = None) -> tuple[bool, str]:
        now = now or time.time()
        if self.used:
            self.audit.append({"event": "pairing_rejected_replay"})
            return False, "pairing_code_already_used"
        if now > self.expires_at:
            self.audit.append({"event": "pairing_rejected_expired"})
            return False, "pairing_code_expired"
        if not hmac.compare_digest(hash_pairing_code(code), self.code_hash):
            self.audit.append({"event": "pairing_rejected_invalid"})
            return False, "pairing_code_invalid"
        self.used = True
        self.audit.append({"event": "pairing_redeemed", "engine_id": self.engine_id})
        return True, "paired"
