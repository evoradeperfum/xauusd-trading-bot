"""Heartbeat file: the watchdog/health signal (doc 08, section 1)."""

from __future__ import annotations

import json
import os
import time
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class Heartbeat:
    pid: int
    started_at_utc_ms: int
    updated_at_utc_ms: int
    state: str  # starting | running | stopping | stopped
    mode: str

    def age_ms(self, now_ms: int | None = None) -> int:
        return (now_ms if now_ms is not None else int(time.time() * 1000)) - self.updated_at_utc_ms


def write_heartbeat(path: Path, heartbeat: Heartbeat) -> None:
    """Write atomically (temp file + replace) so readers never see a partial file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(asdict(heartbeat)), encoding="utf-8")
    os.replace(tmp, path)


def read_heartbeat(path: Path) -> Heartbeat | None:
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return Heartbeat(**data)
    except (ValueError, TypeError, OSError):
        return None
