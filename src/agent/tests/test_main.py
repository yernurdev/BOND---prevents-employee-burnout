import os
import signal
import subprocess
import sys
import threading

import pytest

from bond_agent import __version__
from bond_agent.__main__ import main, run
from bond_agent.settings import load_settings


def test_run_returns_when_stopped():
    stop = threading.Event()
    stop.set()
    run(load_settings({}), stop)


def test_bad_setting_stops_start(monkeypatch, capsys):
    monkeypatch.setenv("AGENT_BATCH_INTERVAL_SECONDS", "0")
    assert main([]) == 2
    assert "AGENT_BATCH_INTERVAL_SECONDS" in capsys.readouterr().err


def test_version(capsys):
    with pytest.raises(SystemExit) as exit_info:
        main(["--version"])
    assert exit_info.value.code == 0
    assert capsys.readouterr().out.strip() == __version__


@pytest.mark.skipif(sys.platform == "win32", reason="SIGTERM kills the process on Windows")
def test_agent_starts_and_stops_on_sigterm(tmp_path):
    agent = subprocess.Popen(
        [sys.executable, "-m", "bond_agent"],
        cwd=tmp_path,
        env={**os.environ, "LOG_LEVEL": "info"},
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        assert "started" in agent.stderr.readline()
        agent.send_signal(signal.SIGTERM)
        _, err = agent.communicate(timeout=10)
    finally:
        agent.kill()
    assert agent.returncode == 0
    assert "agent stopped" in err
