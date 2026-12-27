import json
from pathlib import Path

import pytest

from xauusd_bot.app.health import read_heartbeat
from xauusd_bot.app.lifecycle import Application
from xauusd_bot.cli import main
from xauusd_bot.config.models import AppConfig


def _write_config(tmp_path: Path) -> Path:
    path = tmp_path / "config.toml"
    path.write_text(
        f"""
[data]
directory = "{tmp_path / 'data'}"
poll_interval_ms = 50

[app]
heartbeat_file = "{tmp_path / 'data' / 'heartbeat.json'}"
stop_file = "{tmp_path / 'STOP'}"

[logging]
directory = "{tmp_path / 'logs'}"
console = false
""",
        encoding="utf-8",
    )
    return path


def test_cli_status_not_running(tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
    assert main(["--config", str(_write_config(tmp_path)), "status"]) == 0
    assert json.loads(capsys.readouterr().out)["state"] == "not_running"


def test_cli_run_readonly_then_status(tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
    cfg = _write_config(tmp_path)
    assert main(["--config", str(cfg), "run", "--duration-seconds", "0.2"]) == 0
    assert main(["--config", str(cfg), "status"]) == 0
    status = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert status["state"] == "stopped"
    assert status["mode"] == "readonly"


def test_cli_future_commands_not_implemented(tmp_path: Path) -> None:
    cfg = _write_config(tmp_path)
    for command in ("probe", "collect", "measure", "backtest"):
        assert main(["--config", str(cfg), command]) == 2


def test_cli_invalid_config(tmp_path: Path) -> None:
    path = tmp_path / "bad.toml"
    path.write_text("[data]\npoll_interval_ms = 1\n", encoding="utf-8")
    assert main(["--config", str(path), "status"]) == 2


def test_graceful_shutdown_via_stop_file(config: AppConfig) -> None:
    config.app.stop_file.write_text("stop\n", encoding="utf-8")
    app = Application(config)
    assert app.run(duration_seconds=5) == 0
    heartbeat = read_heartbeat(config.app.heartbeat_file)
    assert heartbeat is not None
    assert heartbeat.state == "stopped"


def test_graceful_shutdown_via_request_stop(config: AppConfig) -> None:
    app = Application(config, on_cycle=app_request_stop(app_holder := []))
    app_holder.append(app)
    assert app.run(duration_seconds=5) == 0
    heartbeat = read_heartbeat(config.app.heartbeat_file)
    assert heartbeat is not None and heartbeat.state == "stopped"


def app_request_stop(holder: list):
    def _cycle() -> None:
        if holder:
            holder[0].request_stop("test")

    return _cycle
