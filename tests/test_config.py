from pathlib import Path

import pytest

from xauusd_bot.config.loader import ConfigError, load_config


def test_defaults_load() -> None:
    cfg = load_config(environ={})
    assert cfg.account.expect_demo is True
    assert cfg.symbol.discovery_pattern == "*XAUUSD*"
    assert cfg.data.poll_interval_ms == 500


def test_toml_file_loads(tmp_path: Path) -> None:
    path = tmp_path / "config.toml"
    path.write_text(
        '[symbol]\nname = "XAUUSD"\n[data]\npoll_interval_ms = 250\n', encoding="utf-8"
    )
    cfg = load_config(path, environ={})
    assert cfg.symbol.name == "XAUUSD"
    assert cfg.data.poll_interval_ms == 250


def test_env_override_wins_over_toml(tmp_path: Path) -> None:
    path = tmp_path / "config.toml"
    path.write_text("[data]\npoll_interval_ms = 250\n", encoding="utf-8")
    cfg = load_config(path, environ={"XAUUSD_BOT__DATA__POLL_INTERVAL_MS": "100"})
    assert cfg.data.poll_interval_ms == 100


def test_unknown_toml_key_rejected(tmp_path: Path) -> None:
    path = tmp_path / "config.toml"
    path.write_text("[data]\ncontract_size = 100\n", encoding="utf-8")
    with pytest.raises(ConfigError):
        load_config(path, environ={})


def test_unknown_env_override_rejected() -> None:
    with pytest.raises(ConfigError, match="Unknown environment override"):
        load_config(environ={"XAUUSD_BOT__DATA__CONTRACT_SIZE": "100"})


def test_invalid_value_rejected() -> None:
    with pytest.raises(ConfigError):
        load_config(environ={"XAUUSD_BOT__DATA__POLL_INTERVAL_MS": "1"})


def test_invalid_level_rejected(tmp_path: Path) -> None:
    path = tmp_path / "config.toml"
    path.write_text('[logging]\nlevel = "VERBOSE"\n', encoding="utf-8")
    with pytest.raises(ConfigError):
        load_config(path, environ={})


def test_missing_file_rejected(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="not found"):
        load_config(tmp_path / "nope.toml", environ={})


def test_malformed_toml_rejected(tmp_path: Path) -> None:
    path = tmp_path / "config.toml"
    path.write_text("[data\n", encoding="utf-8")
    with pytest.raises(ConfigError, match="Invalid TOML"):
        load_config(path, environ={})
