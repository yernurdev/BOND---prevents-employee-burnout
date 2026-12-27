import subprocess
import sys
import threading
import time
import uuid
from pathlib import Path

import pytest

from bond_agent import __main__ as cli
from bond_agent import consent, link, startlink
from bond_agent.client import Link, LinkExpiredError
from bond_agent.settings import Settings
from bond_agent.single import AlreadyRunning, single
from bond_agent.store import Store

EMPLOYEE, HR = "u_8f3a2b1c9d0e", "u_4d7e1f60a2b8"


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
    monkeypatch.setattr(cli.signal, "signal", lambda *_: None)
    store = Store(tmp_path / "agent.db")
    store.set("device_token", "t")
    consent.give(store)
    store.close()
    with single(tmp_path / "agent.lock"):
        assert cli.main([]) == 2
    assert "already running" in capsys.readouterr().err


def test_waits_until_the_other_agent_ends(tmp_path):
    path = tmp_path / "agent.lock"
    held, release = threading.Event(), threading.Event()

    def other():
        with single(path):
            held.set()
            release.wait(5)

    thread = threading.Thread(target=other)
    thread.start()
    assert held.wait(5)
    threading.Timer(0.2, release.set).start()
    with single(path, wait_s=5):
        assert release.is_set()
    thread.join()


class FakeAgent:
    """The parts around run(): who is connected, who agrees in the browser, what is collected."""

    def __init__(self, monkeypatch, data_dir, agrees=True):
        self.asked, self.collected = 0, []
        self.agrees = agrees
        self.store = Store(data_dir / "agent.db")
        self.settings = Settings("http://test", 300, 20, data_dir)
        monkeypatch.setattr(cli, "GatewayClient", lambda url: self)
        monkeypatch.setattr(cli.signal, "signal", lambda *_: None)
        monkeypatch.setattr(cli.agent, "run", self.collect)
        monkeypatch.setattr(link, "ASK_EVERY_S", 0.001)
        monkeypatch.setattr(link.webbrowser, "open", lambda url: None)
        monkeypatch.setattr(link.connect, "__defaults__", (lambda url: None, lambda: None))

    def connected_as(self, user):
        self.store.set("user_id", user)
        self.store.set("device_token", "old")
        consent.give(self.store)

    def collect(self, store, client, stop):
        self.collected.append((store.get("user_id"), store.get("device_token")))

    def use_device(self, token): ...
    def close(self): ...

    def new_link(self, system, version):
        self.asked += 1
        return Link("s", "http://localhost:5173/connect?code=a", 1)

    def pick_up_token(self, secret):
        if not self.agrees:
            raise LinkExpiredError
        return "new"

    def sign_in(self):
        return HR


@pytest.fixture
def fake(monkeypatch, tmp_path):
    fake = FakeAgent(monkeypatch, tmp_path)
    yield fake
    fake.store.close()


@pytest.mark.parametrize("user", [None, EMPLOYEE])
def test_same_account_starts_without_questions(fake, user):
    fake.connected_as(EMPLOYEE)
    assert cli.run(fake.settings, user) == 0
    assert fake.asked == 0
    assert fake.collected == [(EMPLOYEE, "old")]


def test_another_account_is_asked_and_replaces_the_running_agent(fake, tmp_path):
    fake.connected_as(EMPLOYEE)
    held = threading.Event()
    left = []

    def running():  # like the loop of agent.run
        with single(tmp_path / "agent.lock"):
            held.set()
            for _ in range(500):
                if not consent.is_given(fake.store):
                    break
                time.sleep(0.01)
            left.append(fake.store.get("user_id"))

    thread = threading.Thread(target=running)
    thread.start()
    assert held.wait(5)
    assert cli.run(fake.settings, HR) == 0
    thread.join()
    assert fake.asked == 1
    assert left == [EMPLOYEE]  # it was over before the account changed
    assert fake.collected == [(HR, "new")]


def test_not_now_leaves_the_running_agent_alone(fake, tmp_path):
    fake.connected_as(EMPLOYEE)
    fake.agrees = False
    with single(tmp_path / "agent.lock"):
        assert cli.run(fake.settings, HR) == 2
    assert consent.is_given(fake.store)
    assert fake.store.get("user_id") == EMPLOYEE
    assert fake.collected == []


@pytest.mark.parametrize(
    ("url", "user"),
    [
        ("bond://start", None),
        ("bond://start/", None),
        (f"bond://start?user={HR}", HR),
        (f"bond://start/?user={HR}", HR),
    ],
)
def test_reads_the_account_from_the_link(url, user):
    assert startlink.asked_user(url) == user


@pytest.mark.parametrize(
    "url",
    [
        "",
        "withdraw",
        "bond://withdraw",
        "bond://start?user=hr@bond.test",
        f"bond://start?user={HR}&x=1",
        f"bond://start?user={HR}\n",
        f"bond://start?user={HR} --version",
    ],
)
def test_refuses_any_other_link(monkeypatch, capsys, url):
    monkeypatch.setattr(cli, "run", lambda *_: pytest.fail("started"))
    monkeypatch.setattr("builtins.input", lambda text: "")
    monkeypatch.chdir(Path.cwd())  # open_from_link changes it
    assert cli.main(["open", url]) == 2
    assert "not from the BOND dashboard" in capsys.readouterr().err


def test_link_is_one_argument():
    assert startlink.command().endswith('-P -m bond_agent open "%1"')


@pytest.mark.parametrize(("code", "waits"), [(0, 0), (2, 1)])
def test_open_uses_the_agent_folder_and_keeps_errors_on_screen(monkeypatch, tmp_path, code, waits):
    monkeypatch.chdir(tmp_path)  # a browser starts it anywhere
    folders, asked = [], []
    monkeypatch.setattr(cli, "_start", lambda command: folders.append(Path.cwd()) or code)
    monkeypatch.setattr("builtins.input", asked.append)
    assert cli.open_from_link("bond://start") == code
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
