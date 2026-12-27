"""Engine identity: stable UUID + public keys, persisted locally."""
from __future__ import annotations
import hashlib
import json
import uuid
from dataclasses import dataclass
from pathlib import Path
from xauusd_bot.remote_agent.keystore import EngineKeys, KeyStore

@dataclass(frozen=True)
class EngineIdentity:
    engine_id: str
    encryption_public_key_b64: str
    signing_public_key_b64: str

    @property
    def fingerprint(self) -> str:
        digest = hashlib.sha256(
            (self.encryption_public_key_b64 + self.signing_public_key_b64).encode()
        ).hexdigest()
        return ":".join(digest[i:i+4] for i in range(0, 32, 4))

class IdentityStore:
    def __init__(self, state_dir: Path, keystore: KeyStore) -> None:
        self._path = state_dir / "identity.json"
        self._keystore = keystore
        self._dir = state_dir

    def load_or_create(self) -> tuple[EngineIdentity, EngineKeys]:
        keys, _ = self._keystore.load_or_create()
        if self._path.is_file():
            data = json.loads(self._path.read_text(encoding="utf-8"))
            engine_id = str(data["engine_id"])
        else:
            engine_id = str(uuid.uuid4())
            self._dir.mkdir(parents=True, exist_ok=True)
            self._path.write_text(json.dumps({"engine_id": engine_id}), encoding="utf-8")
        identity = EngineIdentity(engine_id, keys.encryption_public_b64, keys.signing_public_b64)
        return identity, keys

    def rotate_keys(self, identity: EngineIdentity) -> tuple[EngineIdentity, EngineKeys]:
        keys = self._keystore.rotate()
        return EngineIdentity(identity.engine_id, keys.encryption_public_b64,
                              keys.signing_public_b64), keys

    def revoke(self) -> None:
        self._keystore.revoke()
        self._path.unlink(missing_ok=True)
