import json
import os
import signal
import subprocess
import sys
import threading
import time
from datetime import UTC, datetime
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from bond_agent import agent, consent, remote
from bond_agent.client import Answer, Unavailable
from bond_agent.events import KeyClass, KeyStroke
from bond_agent.store import Store

USER = "u_8f3a2b1c9d0e"
WINDOW_START = 1_798_000_200


def make_batch():
    start = datetime.fromtimestamp(WINDOW_START, UTC).isoformat()
    return {"batch_id": "old", "pseudo_user_id": USER, "windows": [{"start": start}]}


class FakeClient:
    def __init__(self, user_id=USER, online=True):
        self.user_id = user_id
        self.online = online
        self.calls = 0
        self.batches = []
        self.stopped = False
        self.reports = []

    def sign_in(self):
        self.calls += 1
        if not self.online:
            raise Unavailable("ConnectError")
        return self.user_id

    def check_in(self, user_id, collecting):
        if not self.online:
            raise Unavailable("ConnectError")
        self.reports.append(collecting)
        return self.stopped

    def send(self, batch):
        if not self.online:
            raise Unavailable("ConnectError")
        self.batches.append(batch)
        return Answer.STORED


class FakeCapture:
    def __init__(self, emit, then):
        self.emit, self.then = emit, then
        self.running = False
        self.was_started = False

    def start(self):
        self.running = self.was_started = True
        now = time.time()
        self.emit(KeyStroke(now, now, KeyClass.OTHER))
        self.then()

    def stop(self):
        self.running = False


class FastEvent:
    def __init__(self, event):
        self.event = event

    def wait(self, timeout):
        return self.event.is_set()


def run(store, client, then=None, active_window=lambda: 1):
    stop = threading.Event()
    captures = []

    def make_capture(emit):
        captures.append(FakeCapture(emit, then or stop.set))
        return captures[0]

    agent.run(store, client, stop, make_capture, active_window)
    return captures[0]


def test_nothing_happens_before_consent(store):
    client = FakeClient()
    with pytest.raises(agent.AgentError, match="consent"):
        agent.run(store, client, threading.Event(), lambda emit: pytest.fail("capture"))
    assert client.calls == 0
    assert store.count_batches() == 0


def test_collects_and_sends_after_consent(store, schema):
    consent.give(store)
    client = FakeClient()
    capture = run(store, client)
    assert capture.was_started and not capture.running
    assert len(client.batches) == 1
    schema.validate(client.batches[0])


def test_window_switches_are_in_the_batch(store):
    consent.give(store)
    client = FakeClient()
    stop = threading.Event()
    windows = iter([1, 2, None, 2, 1])

    def active_window():
        window = next(windows, "end")
        if window == "end":
            stop.set()
            return None
        return window

    agent.run(store, client, FastEvent(stop), lambda emit: FakeCapture(emit, int), active_window)
    assert sum(b["windows"][0]["window_switches"] for b in client.batches) == 2


def test_withdrawal_stops_capture_and_drops_the_open_window(store):
    consent.give(store)
    client = FakeClient()
    started = time.monotonic()
    capture = run(store, client, then=lambda: consent.withdraw(store))
    assert time.monotonic() - started < 5  # FR-34
    assert not capture.running
    assert client.batches == []
    assert store.count_batches() == 0


def test_the_stop_button_works_without_a_restart(store, monkeypatch):
    monkeypatch.setattr(remote, "CHECK_EVERY_S", 0.02)
    consent.give(store)
    store.add_batch(make_batch(), [WINDOW_START], time.time())
    client = FakeClient()
    client.send = lambda batch: Answer.STOPPED
    stop = threading.Event()
    captures = []

    def make_capture(emit):
        captures.append(FakeCapture(emit, int))
        return captures[0]

    def wait_for(condition):
        end = time.monotonic() + 8
        while not condition():
            assert time.monotonic() < end
            time.sleep(0.02)

    thread = threading.Thread(
        target=agent.run, args=(store, client, stop, make_capture, lambda: 1), daemon=True
    )
    thread.start()
    try:
        wait_for(lambda: captures and captures[0].running)
        client.stopped = True
        wait_for(lambda: not captures[0].running)
        wait_for(lambda: client.reports[-1] is False)
        assert store.count_batches() == 0
        assert store.active_windows(USER, 0, time.time() + 1) == []
        client.stopped = False
        wait_for(lambda: captures[0].running)
    finally:
        stop.set()
        thread.join(5)
    assert consent.is_given(store)


def test_stopped_stays_stopped_after_an_offline_restart(store):
    consent.give(store)
    client = FakeClient()
    client.stopped = True
    stop = threading.Event()
    stop.set()
    for online in (True, False):
        client.online = online
        captures = []

        def make_capture(emit, captures=captures):
            captures.append(FakeCapture(emit, int))
            return captures[0]

        agent.run(store, client, stop, make_capture, lambda: 1)
        assert not captures[0].was_started


def test_a_new_consent_text_asks_again(store, monkeypatch):
    consent.give(store)
    monkeypatch.setattr(consent, "VERSION", consent.VERSION + 1)
    assert not consent.is_given(store)


def test_offline_start_uses_the_last_account(store):
    consent.give(store)
    run(store, FakeClient())
    run_later = FakeClient(online=False)
    store.add_batch({"batch_id": "x", "pseudo_user_id": USER}, [], time.time())
    run(store, run_later)
    assert store.count_batches() >= 1


def test_first_start_needs_the_server(store):
    consent.give(store)
    with pytest.raises(agent.AgentError, match="first start"):
        run(store, FakeClient(online=False))


def test_another_account_needs_its_own_consent(store):
    consent.give(store)
    run(store, FakeClient())
    other = FakeClient(user_id="u_4d7e1f60a2b8")
    with pytest.raises(agent.AgentError, match="own consent"):
        run(store, other)
    assert not consent.is_given(store)
    consent.give(store)
    run(store, other)


@pytest.mark.skipif(sys.platform != "darwin", reason="needs live capture and SIGTERM")
def test_the_process_starts_and_stops_on_sigterm(tmp_path):
    class Gateway(BaseHTTPRequestHandler):
        def do_POST(self):  # noqa: N802 (name from http.server)
            self.answer({"access_token": "t"})

        def do_GET(self):  # noqa: N802
            self.answer({"user_id": USER})

        def answer(self, body):
            self.rfile.read(int(self.headers.get("Content-Length", 0)))
            self.send_response(202 if self.path.endswith("batches") else 200)
            self.end_headers()
            self.wfile.write(json.dumps(body).encode())

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Gateway)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    store = Store(tmp_path / "agent.db")
    consent.give(store)
    store.close()
    process = subprocess.Popen(
        [sys.executable, "-m", "bond_agent"],
        cwd=tmp_path,
        env=os.environ
        | {
            "AGENT_GATEWAY_URL": f"http://127.0.0.1:{server.server_port}",
            "AGENT_DATA_DIR": str(tmp_path),
            "AGENT_EMAIL": "a@bond.test",
            "AGENT_PASSWORD": "secret-123",
            "LOG_LEVEL": "info",
        },
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        lines = []
        while "started" not in (lines or [""])[-1]:
            lines.append(process.stderr.readline())
            assert lines[-1], "".join(lines)
        process.send_signal(signal.SIGTERM)
        _, rest = process.communicate(timeout=10)
    finally:
        process.kill()
        server.shutdown()
    assert process.returncode == 0
    assert "agent stopped" in rest
    assert "secret-123" not in "".join(lines) + rest
