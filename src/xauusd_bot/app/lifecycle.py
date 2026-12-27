"""Basic application lifecycle with graceful shutdown.

Step 1 scope: start, heartbeat loop, stop-file / signal handling, clean
shutdown. No MT5 connection, no strategy evaluation, no execution.
"""

from __future__ import annotations

import os
import signal
import threading
import time
from collections.abc import Callable

from xauusd_bot.app.health import Heartbeat, write_heartbeat
from xauusd_bot.config.models import AppConfig
from xauusd_bot.logging_.setup import get_logger

log = get_logger("app")


class Application:
    def __init__(
        self,
        config: AppConfig,
        mode: str = "readonly",
        on_cycle: Callable[[], None] | None = None,
    ) -> None:
        self._config = config
        self._mode = mode
        self._on_cycle = on_cycle
        self._stop_event = threading.Event()
        self._started_at_ms = int(time.time() * 1000)

    @property
    def stopping(self) -> bool:
        return self._stop_event.is_set()

    def request_stop(self, reason: str = "requested") -> None:
        log.info("stop_requested", extra={"fields": {"reason": reason}})
        self._stop_event.set()

    def _heartbeat(self, state: str) -> None:
        write_heartbeat(
            self._config.app.heartbeat_file,
            Heartbeat(
                pid=os.getpid(),
                started_at_utc_ms=self._started_at_ms,
                updated_at_utc_ms=int(time.time() * 1000),
                state=state,
                mode=self._mode,
            ),
        )

    def _install_signal_handlers(self) -> None:
        # Signal handlers can only be installed from the main thread.
        if threading.current_thread() is not threading.main_thread():
            return
        for sig in (signal.SIGINT, signal.SIGTERM):
            try:
                signal.signal(sig, lambda *_: self.request_stop(f"signal {sig}"))
            except (ValueError, OSError):  # pragma: no cover - platform dependent
                pass

    def run(self, duration_seconds: float | None = None) -> int:
        """Run the heartbeat loop until stop is requested, the stop file
        appears, or ``duration_seconds`` elapses. Returns exit code 0."""
        self._install_signal_handlers()
        self._heartbeat("starting")
        log.info(
            "application_started",
            extra={"fields": {"mode": self._mode, "pid": os.getpid()}},
        )
        deadline = None if duration_seconds is None else time.monotonic() + duration_seconds
        interval = self._config.data.poll_interval_ms / 1000.0
        try:
            while not self._stop_event.is_set():
                if self._config.app.stop_file.is_file():
                    self.request_stop("stop file present")
                    break
                if deadline is not None and time.monotonic() >= deadline:
                    break
                self._heartbeat("running")
                if self._on_cycle is not None:
                    self._on_cycle()
                self._stop_event.wait(interval)
        finally:
            self._heartbeat("stopping")
            log.info("application_stopping", extra={"fields": {"mode": self._mode}})
            self._heartbeat("stopped")
        return 0
