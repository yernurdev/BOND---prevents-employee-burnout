import threading

import pytest

from bond_agent.client import Answer, SignInError, Unavailable
from bond_agent.sender import Sender
from bond_agent.store import KEEP_SECONDS

USER = "u_8f3a2b1c9d0e"


class FakeClient:
    """Gives the prepared answers in turn, then accepts everything."""

    def __init__(self, *answers):
        self.answers = list(answers)
        self.sent = []
        self.called = threading.Event()

    def send(self, batch):
        self.sent.append(batch["batch_id"])
        self.called.set()
        answer = self.answers.pop(0) if self.answers else Answer.STORED
        if isinstance(answer, Exception):
            raise answer
        return answer


@pytest.fixture
def add(store):
    def add(batch_id, now=0.0):
        store.add_batch({"batch_id": batch_id, "pseudo_user_id": USER}, [], now)

    return add


def make_sender(store, client, now=0.0):
    return Sender(store, client, USER, clock=lambda: now)


def test_sends_the_oldest_first_and_empties_the_queue(store, add):
    add("a")
    add("b")
    client = FakeClient()
    assert make_sender(store, client).send_all()
    assert client.sent == ["a", "b"]
    assert store.count_batches() == 0


@pytest.mark.parametrize("error", [Unavailable("status 503"), SignInError()])
def test_keeps_the_batch_after_an_error_and_sends_the_same_one_later(store, add, error):
    add("a")
    add("b")
    client = FakeClient(Answer.STORED, error)
    sender = make_sender(store, client)
    assert not sender.send_all()
    assert store.count_batches() == 1
    assert sender.send_all()
    assert client.sent == ["a", "b", "b"]


def test_a_refused_batch_does_not_block_the_next_one(store, add):
    add("bad")
    add("good")
    client = FakeClient(Answer.REFUSED)
    assert make_sender(store, client).send_all()
    assert client.sent == ["bad", "good"]


def test_batches_older_than_7_days_are_not_sent(store, add):
    add("old", now=0)
    client = FakeClient()
    assert make_sender(store, client, now=KEEP_SECONDS + 1).send_all()
    assert client.sent == []
    assert store.count_batches() == 0


def test_wake_sends_in_the_background(store, add):
    client = FakeClient()
    sender = make_sender(store, client)
    sender.start()
    add("a")
    sender.wake()
    assert client.called.wait(5)
    sender.stop()
    assert store.count_batches() == 0


def test_stop_sends_what_is_left_without_waiting_for_the_next_try(store, add, monkeypatch):
    monkeypatch.setattr("bond_agent.sender.FIRST_DELAY_S", 60.0)
    add("a")
    client = FakeClient(Unavailable("status 503"))
    sender = make_sender(store, client)
    sender.start()
    assert client.called.wait(5)
    sender.stop(timeout=5)
    assert client.sent == ["a", "a"]
    assert store.count_batches() == 0
