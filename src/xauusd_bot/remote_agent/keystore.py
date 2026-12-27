"""Key management: separate X25519 (encryption) and Ed25519 (signing) keys.

Private keys are protected at rest with Windows DPAPI on Windows. On
non-Windows (development/tests only) a 0600-permission file fallback is
used and clearly reported as such. Private keys are never logged.
"""
from __future__ import annotations

import base64
import os
import sys
from dataclasses import dataclass
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey


def _b64(raw: bytes) -> str:
    return base64.b64encode(raw).decode()


def _unb64(text: str) -> bytes:
    return base64.b64decode(text)


class SecretProtector:
    """Protect/unprotect bytes at rest (DPAPI on Windows)."""

    def __init__(self, force_fallback: bool = False) -> None:
        self._windows = sys.platform == "win32" and not force_fallback

    @property
    def backend(self) -> str:
        return "windows-dpapi" if self._windows else "dev-file-0600"

    def protect(self, plaintext: bytes) -> bytes:
        if self._windows:
            return _dpapi_protect(plaintext)
        return b"DEV1:" + plaintext

    def unprotect(self, blob: bytes) -> bytes:
        if self._windows:
            return _dpapi_unprotect(blob)
        if not blob.startswith(b"DEV1:"):
            raise ValueError("Unrecognised protected-secret format")
        return blob[5:]


def _dpapi_protect(plaintext: bytes) -> bytes:  # pragma: no cover - Windows only
    import ctypes
    from ctypes import wintypes

    class DataBlob(ctypes.Structure):
        _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]

    buf = ctypes.create_string_buffer(plaintext, len(plaintext))
    blob_in = DataBlob(len(plaintext), buf)
    blob_out = DataBlob()
    if not ctypes.windll.crypt32.CryptProtectData(
        ctypes.byref(blob_in), None, None, None, None, 0, ctypes.byref(blob_out)
    ):
        raise OSError("DPAPI CryptProtectData failed")
    try:
        return ctypes.string_at(blob_out.pbData, blob_out.cbData)
    finally:
        ctypes.windll.kernel32.LocalFree(blob_out.pbData)


def _dpapi_unprotect(blob: bytes) -> bytes:  # pragma: no cover - Windows only
    import ctypes
    from ctypes import wintypes

    class DataBlob(ctypes.Structure):
        _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]

    buf = ctypes.create_string_buffer(blob, len(blob))
    blob_in = DataBlob(len(blob), buf)
    blob_out = DataBlob()
    if not ctypes.windll.crypt32.CryptUnprotectData(
        ctypes.byref(blob_in), None, None, None, None, 0, ctypes.byref(blob_out)
    ):
        raise OSError("DPAPI CryptUnprotectData failed")
    try:
        return ctypes.string_at(blob_out.pbData, blob_out.cbData)
    finally:
        ctypes.windll.kernel32.LocalFree(blob_out.pbData)


@dataclass
class EngineKeys:
    encryption_private: X25519PrivateKey
    signing_private: Ed25519PrivateKey

    @property
    def encryption_public_b64(self) -> str:
        return _b64(self.encryption_private.public_key().public_bytes(
            serialization.Encoding.Raw, serialization.PublicFormat.Raw))

    @property
    def signing_public_b64(self) -> str:
        return _b64(self.signing_private.public_key().public_bytes(
            serialization.Encoding.Raw, serialization.PublicFormat.Raw))

    def sign(self, message: bytes) -> str:
        return _b64(self.signing_private.sign(message))


def generate_keys() -> EngineKeys:
    """Separate keypairs — never reuse one key for both purposes."""
    return EngineKeys(X25519PrivateKey.generate(), Ed25519PrivateKey.generate())


class KeyStore:
    def __init__(self, state_dir: Path, protector: SecretProtector | None = None) -> None:
        self._dir = state_dir
        self._protector = protector or SecretProtector()
        self._path = state_dir / "engine_keys.protected"

    @property
    def backend(self) -> str:
        return self._protector.backend

    def exists(self) -> bool:
        return self._path.is_file()

    def save(self, keys: EngineKeys) -> None:
        self._dir.mkdir(parents=True, exist_ok=True)
        enc = keys.encryption_private.private_bytes(
            serialization.Encoding.Raw, serialization.PrivateFormat.Raw, serialization.NoEncryption())
        sig = keys.signing_private.private_bytes(
            serialization.Encoding.Raw, serialization.PrivateFormat.Raw, serialization.NoEncryption())
        blob = self._protector.protect(enc + sig)  # fixed 32+32 bytes
        self._path.write_bytes(blob)
        if sys.platform != "win32":
            os.chmod(self._path, 0o600)

    def load(self) -> EngineKeys:
        raw = self._protector.unprotect(self._path.read_bytes())
        if len(raw) != 64:
            raise ValueError("Corrupt protected key material")
        enc_raw, sig_raw = raw[:32], raw[32:]
        return EngineKeys(
            X25519PrivateKey.from_private_bytes(enc_raw),
            Ed25519PrivateKey.from_private_bytes(sig_raw),
        )

    def load_or_create(self) -> tuple[EngineKeys, bool]:
        if self.exists():
            return self.load(), False
        keys = generate_keys()
        self.save(keys)
        return keys, True

    def rotate(self) -> EngineKeys:
        keys = generate_keys()
        self.save(keys)
        return keys

    def revoke(self) -> None:
        """Delete local private keys; engine must re-pair with new identity."""
        self._path.unlink(missing_ok=True)
