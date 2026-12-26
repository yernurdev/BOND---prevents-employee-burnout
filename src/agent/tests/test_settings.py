import logging
from pathlib import Path

import pytest

from bond_agent.settings import SettingsError, load_settings


def test_defaults():
    settings = load_settings({})
    assert settings.gateway_url == "http://localhost:8080/api/v1"
    assert settings.window_seconds == 300
    assert settings.log_level == logging.INFO


def test_values_come_from_env():
    settings = load_settings(
        {
            "AGENT_GATEWAY_URL": "https://bond.example.com/api/v1/",
            "AGENT_BATCH_INTERVAL_SECONDS": "600",
            "LOG_LEVEL": "DEBUG",
        }
    )
    assert settings.gateway_url == "https://bond.example.com/api/v1"
    assert settings.window_seconds == 600
    assert settings.log_level == logging.DEBUG


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("AGENT_GATEWAY_URL", "http://bond.example.com/api/v1"),
        ("AGENT_GATEWAY_URL", "ftp://localhost"),
        ("AGENT_GATEWAY_URL", "localhost:8080"),
        ("AGENT_BATCH_INTERVAL_SECONDS", "five"),
        ("AGENT_BATCH_INTERVAL_SECONDS", "0"),
        ("AGENT_BATCH_INTERVAL_SECONDS", "-300"),
        ("AGENT_BATCH_INTERVAL_SECONDS", "420"),
        ("LOG_LEVEL", "loud"),
    ],
)
def test_bad_value_names_the_setting(name, value):
    with pytest.raises(SettingsError, match=name):
        load_settings({name: value})


def test_data_dir_and_account(tmp_path):
    settings = load_settings(
        {"AGENT_DATA_DIR": str(tmp_path), "AGENT_EMAIL": "a@bond.test", "AGENT_PASSWORD": "secret"}
    )
    assert settings.data_dir == tmp_path
    assert (settings.email, settings.password) == ("a@bond.test", "secret")
    assert "secret" not in repr(settings)


@pytest.mark.parametrize(
    ("platform", "env", "expected"),
    [
        ("darwin", {}, Path.home() / "Library/Application Support/BOND"),
        ("win32", {"LOCALAPPDATA": "local"}, Path("local/BOND")),
        ("linux", {}, Path.home() / ".local/share/bond"),
    ],
)
def test_default_data_dir(monkeypatch, platform, env, expected):
    monkeypatch.setattr("bond_agent.settings.sys.platform", platform)
    assert load_settings(env).data_dir == expected
