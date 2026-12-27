"""TOML + environment configuration loading.

Precedence: environment > TOML file > built-in defaults.
Environment overrides use ``XAUUSD_BOT__<SECTION>__<KEY>=value``,
e.g. ``XAUUSD_BOT__DATA__POLL_INTERVAL_MS=250``. Unknown override keys are
an error, matching the strict schema.
"""

from __future__ import annotations

import os
import tomllib
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from xauusd_bot.config.models import AppConfig

ENV_PREFIX = "XAUUSD_BOT__"


class ConfigError(Exception):
    """Configuration is missing, malformed, or invalid."""


def _known_env_keys() -> dict[str, tuple[str, str]]:
    keys: dict[str, tuple[str, str]] = {}
    for section_name, field in AppConfig.model_fields.items():
        section_model = field.annotation
        for key in section_model.model_fields:  # type: ignore[union-attr]
            keys[f"{ENV_PREFIX}{section_name.upper()}__{key.upper()}"] = (section_name, key)
    return keys


def _apply_env_overrides(data: dict[str, Any], environ: Mapping[str, str]) -> dict[str, Any]:
    known = _known_env_keys()
    for env_key, value in environ.items():
        if not env_key.startswith(ENV_PREFIX):
            continue
        if env_key not in known:
            raise ConfigError(f"Unknown environment override: {env_key}")
        section, key = known[env_key]
        data.setdefault(section, {})[key] = value
    return data


def load_config(
    path: str | Path | None = None,
    environ: Mapping[str, str] | None = None,
) -> AppConfig:
    """Load and validate configuration.

    ``path=None`` means defaults plus environment overrides only.
    Raises :class:`ConfigError` naming the problem; never returns a
    partially-valid config.
    """
    data: dict[str, Any] = {}
    if path is not None:
        config_path = Path(path)
        if not config_path.is_file():
            raise ConfigError(f"Config file not found: {config_path}")
        try:
            with config_path.open("rb") as handle:
                data = tomllib.load(handle)
        except tomllib.TOMLDecodeError as exc:
            raise ConfigError(f"Invalid TOML in {config_path}: {exc}") from exc
    data = _apply_env_overrides(data, os.environ if environ is None else environ)
    try:
        return AppConfig.model_validate(data)
    except ValidationError as exc:
        raise ConfigError(f"Invalid configuration:\n{exc}") from exc
