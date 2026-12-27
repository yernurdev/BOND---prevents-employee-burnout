import subprocess
import sys
import uuid
from pathlib import Path

import pytest

from bond_agent import __main__ as cli
from bond_agent import startlink
from bond_agent.single import AlreadyRunning, single


def test_only_one_agent_at_a_time(tmp_path):
    path = tmp_path / "data" / "agent.lock"
    with single(path), pytest.raises(AlreadyRunning), single(path):
        pytest.fail("two agents")
    with single(path):
        pass


def test_lock_is_free_after_a_crash(tmp_path):
    path = tmp_path / "agent.lock"
    code = (
        "import os, sys; from pathlib import Path; from bond_agent.single import single\n"
        "with single(Path(sys.argv[1])): os._exit(3)"
    )
    assert subprocess.run([sys.executable, "-c", code, str(path)]).returncode == 3
    with single(path):
        pass


def test_second_start_says_so(monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("AGENT_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("AGENT_BATCH_INTERVAL_SECONDS", "300")
    monkeypatch.setattr(cli, "setup_logging", lambda level: None)
    monkeypatch.setattr(cli, "GatewayClient", lambda url: pytest.fail("connected"))
    with single(tmp_path / "agent.lock"):
        assert cli.main([]) == 2
    assert "already running" in capsys.readouterr().err


def test_link_passes_nothing_to_the_agent():
    assert "%" not in startlink.command().replace(sys.executable, "")
    assert startlink.command().endswith("-P -m bond_agent open")


@pytest.mark.parametrize(("code", "waits"), [(0, 0), (2, 1)])
def test_open_uses_the_agent_folder_and_keeps_errors_on_screen(monkeypatch, tmp_path, code, waits):
    monkeypatch.chdir(tmp_path)  # a browser starts it anywhere
    folders, asked = [], []
    monkeypatch.setattr(cli, "main", lambda argv: folders.append(Path.cwd()) or code)
    monkeypatch.setattr("builtins.input", asked.append)
    assert cli.open_from_link() == code
    assert folders == [Path(cli.__file__).resolve().parents[1]]
    assert len(asked) == waits


@pytest.mark.skipif(sys.platform != "win32", reason="Windows registry")
def test_register_and_unregister(monkeypatch):
    import winreg

    key = rf"Software\Classes\bond-test-{uuid.uuid4().hex}"
    monkeypatch.setattr(startlink, "KEY", key)
    try:
        assert cli.main(["register-link"]) == 0
        saved = winreg.QueryValue(winreg.HKEY_CURRENT_USER, key + r"\shell\open\command")
        assert saved == startlink.command()
    finally:
        assert cli.main(["unregister-link"]) == 0
    with pytest.raises(FileNotFoundError):
        winreg.OpenKey(winreg.HKEY_CURRENT_USER, key)
    assert cli.main(["unregister-link"]) == 0


@pytest.mark.skipif(sys.platform == "win32", reason="not on Windows")
def test_link_is_only_for_windows(capsys):
    assert cli.main(["register-link"]) == 2
    assert "Windows" in capsys.readouterr().err
