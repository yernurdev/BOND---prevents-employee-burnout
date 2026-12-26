import pytest

from bond_agent import __version__, consent
from bond_agent.__main__ import main
from bond_agent.store import Store


@pytest.fixture(autouse=True)
def keep_logging(monkeypatch):
    monkeypatch.setattr("bond_agent.__main__.setup_logging", lambda level: None)


@pytest.fixture(autouse=True)
def own_data_dir(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)  # away from the .env of the repository
    monkeypatch.setenv("AGENT_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.delenv("AGENT_BATCH_INTERVAL_SECONDS", raising=False)


def test_nothing_starts_when_the_server_is_away(monkeypatch, capsys):
    monkeypatch.setenv("AGENT_GATEWAY_URL", "http://127.0.0.1:1")
    monkeypatch.setattr("bond_agent.agent.run", lambda *_: pytest.fail("collecting"))
    assert main([]) == 2
    assert "does not answer" in capsys.readouterr().err


def test_withdraw_forgets_everything(tmp_path, capsys):
    store = Store(tmp_path / "data" / "agent.db")
    consent.give(store)
    store.set("device_token", "t")
    assert main(["withdraw"]) == 0
    assert not consent.is_given(store)
    assert store.get("device_token") is None
    store.close()


def test_window_length_that_the_server_does_not_accept(monkeypatch, capsys):
    monkeypatch.setenv("AGENT_BATCH_INTERVAL_SECONDS", "600")
    assert main([]) == 2
    assert "must be 300" in capsys.readouterr().err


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
