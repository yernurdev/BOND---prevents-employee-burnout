import json
import re
import threading
from pathlib import Path

import httpx
import pytest

from bond_agent import consent, link
from bond_agent.client import GatewayClient

USER = "u_8f3a2b1c9d0e"
PAGE = "http://localhost:5173/connect?code=abc"
CONSENT_TEXT = Path(__file__).resolve().parents[2] / "dashboard/src/connect/ConsentText.tsx"


class Server:
    def __init__(self):
        self.url = PAGE
        self.answers = [(202, {"status": "waiting"}), (200, {"device_token": "d1"})]
        self.asked_for = None

    def __call__(self, request):
        path = request.url.path.removeprefix("/api/v1")
        body = json.loads(request.content or b"null")
        if path == "/devices/link":
            self.asked_for = body["consent_version"]
            return httpx.Response(200, json={"secret": "s", "url": self.url, "expires_in": 600})
        if path == "/devices/pair":
            assert body == {"secret": "s"}
            answer = self.answers.pop(0)
            if isinstance(answer, Exception):
                raise answer
            return httpx.Response(answer[0], json=answer[1])
        if path == "/devices/token":
            assert body == {"device_token": "d1"}
            return httpx.Response(200, json={"access_token": "t"})
        assert path == "/me"
        return httpx.Response(200, json={"user_id": USER})


@pytest.fixture(autouse=True)
def fast(monkeypatch):
    monkeypatch.setattr(link, "ASK_EVERY_S", 0.001)


@pytest.fixture
def server():
    return Server()


def connect(store, server, stop=None):
    pages = []
    client = GatewayClient("http://test/api/v1", transport=httpx.MockTransport(server))
    link.connect(store, client, stop or threading.Event(), lambda text: None, pages.append)
    return pages


def test_agree_in_the_browser_connects_the_computer(store, server):
    server.answers.insert(0, httpx.ConnectError("no route"))
    assert connect(store, server) == [PAGE]
    assert server.asked_for == consent.VERSION
    assert link.is_linked(store)
    assert store.get("device_token") == "d1"
    assert store.get("user_id") == USER


def test_no_consent_without_the_button(store, server):
    server.answers = [(202, {}), (404, {"error": "link_expired"})]
    with pytest.raises(link.NotConnected, match="nobody agreed"):
        connect(store, server)
    assert not consent.is_given(store)
    assert store.get("device_token") is None


def test_can_be_stopped_while_it_waits(store, server):
    stop = threading.Event()
    stop.set()
    with pytest.raises(link.NotConnected):
        connect(store, server, stop)
    assert not link.is_linked(store)


def test_another_person_gets_nothing_of_the_previous_one(store, server):
    store.set("user_id", "u_4d7e1f60a2b8")
    store.add_batch({"batch_id": "x", "pseudo_user_id": "u_4d7e1f60a2b8"}, [300], 0)
    connect(store, server)
    assert store.count_batches() == 0


def test_same_person_keeps_unsent_batches(store, server):
    store.set("user_id", USER)
    store.add_batch({"batch_id": "x", "pseudo_user_id": USER}, [300], 0)
    connect(store, server)
    assert store.count_batches() == 1


def test_opens_only_web_pages(store, server):
    server.url = "file:///etc/passwd"
    with pytest.raises(link.NotConnected, match="wrong address"):
        connect(store, server)


def test_the_dashboard_shows_the_same_consent_version():
    text = CONSENT_TEXT.read_text(encoding="utf-8")
    assert re.search(r"CONSENT_VERSION = (\d+)", text)[1] == str(consent.VERSION)
