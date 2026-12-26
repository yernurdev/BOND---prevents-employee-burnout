"""Agent settings, read from environment variables (see config/.env.example)."""

import logging
import sys
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}
LOG_LEVELS = ("debug", "info", "warning", "error")


class SettingsError(ValueError):
    """A setting has a value the agent cannot work with."""


@dataclass(frozen=True, slots=True)
class Settings:
    gateway_url: str
    window_seconds: int
    log_level: int
    data_dir: Path
    email: str
    password: str = field(repr=False)


def load_settings(env: Mapping[str, str]) -> Settings:
    return Settings(
        gateway_url=_gateway_url(env.get("AGENT_GATEWAY_URL", "http://localhost:8080/api/v1")),
        window_seconds=_window_seconds(env.get("AGENT_BATCH_INTERVAL_SECONDS", "300")),
        log_level=_log_level(env.get("LOG_LEVEL", "info")),
        data_dir=_data_dir(env),
        email=env.get("AGENT_EMAIL", ""),
        password=env.get("AGENT_PASSWORD", ""),
    )


def _gateway_url(value: str) -> str:
    url = urlsplit(value)
    if url.scheme not in ("http", "https") or not url.hostname:
        raise SettingsError("AGENT_GATEWAY_URL must be an http(s) URL")
    if url.scheme == "http" and url.hostname not in LOCAL_HOSTS:
        raise SettingsError("AGENT_GATEWAY_URL must use https outside localhost (NFR-11)")
    return value.rstrip("/")


def _window_seconds(value: str) -> int:
    # Windows start on fixed UTC marks (10:00, 10:05, ...), so the length has to divide an hour.
    try:
        seconds = int(value)
    except ValueError:
        seconds = 0
    if seconds < 60 or 3600 % seconds != 0:
        raise SettingsError("AGENT_BATCH_INTERVAL_SECONDS must be 60 or more and divide 3600")
    return seconds


def _log_level(value: str) -> int:
    if value.lower() not in LOG_LEVELS:
        raise SettingsError(f"LOG_LEVEL must be one of: {', '.join(LOG_LEVELS)}")
    return logging.getLevelNamesMapping()[value.upper()]


def _data_dir(env: Mapping[str, str]) -> Path:
    if value := env.get("AGENT_DATA_DIR"):
        return Path(value).expanduser()
    if sys.platform == "win32":
        return Path(env.get("LOCALAPPDATA") or Path.home() / "AppData/Local") / "BOND"
    if sys.platform == "darwin":
        return Path.home() / "Library/Application Support/BOND"
    return Path.home() / ".local/share/bond"
