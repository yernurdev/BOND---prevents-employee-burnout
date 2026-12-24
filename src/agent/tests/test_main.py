import os
import signal
import subprocess
import sys
import threading

import pytest

from bond_agent import __version__
from bond_agent.__main__ import main, run
from bond_agent.settings import load_settings


@pytest.fixture(autouse=True)
def keep_logging(monkeypatch):
    monkeypatch.setattr("bond_agent.__main__.setup_logging", lambda level: None)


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


def test_check_input_shows_features_and_counts(tmp_path, capsys):
    replay = tmp_path / "events.jsonl"
    replay.write_text(
        '{"type": "key", "pressed_at": 0, "released_at": 0.1, "key_class": "other"}\n'
        '{"type": "key", "pressed_at": 1, "released_at": 1.1, "key_class": "correction"}\n'
        '{"type": "mouse", "at": 2, "action": "move", "x": 1, "y": 1}\n'
    )
    assert main(["check-input", "--replay", str(replay)]) == 0
    window, counts = capsys.readouterr().out.split("}\nkey correction")
    assert '"start": "1970-01-01T00:00:00Z"' in window
    assert '"correction_rate": 0.5' in window
    assert counts == ": 1\nkey other: 1\nmove: 1\ntotal: 3\n"


def test_check_input_reports_a_bad_file(tmp_path, capsys):
    replay = tmp_path / "events.jsonl"
    replay.write_text("secret-123")
    assert main(["check-input", "--replay", str(replay)]) == 2
    err = capsys.readouterr().err
    assert "line 1 is not a valid event" in err
    assert "secret-123" not in err


def test_check_input_reports_a_missing_file(tmp_path, capsys):
    assert main(["check-input", "--replay", str(tmp_path / "none.jsonl")]) == 2
    assert "cannot read" in capsys.readouterr().err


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
