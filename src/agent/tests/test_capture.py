import json
import logging
import pickle
import sys
from dataclasses import dataclass
from types import SimpleNamespace

import pytest

from bond_agent.capture import InputCapture, KeyReducer, MouseReducer, can_listen
from bond_agent.events import KeyClass, KeyStroke, MouseAction

BACKSPACE_CODE = 51
DELETE_CODE = 117


@dataclass(frozen=True)
class FakeKey:
    """Has the same attributes as pynput's KeyCode."""

    vk: int | None
    char: str | None = None


@dataclass(frozen=True)
class FakeSpecialKey:
    """Like a member of pynput's Key enum: the key code is inside value."""

    value: FakeKey


BACKSPACE = FakeSpecialKey(FakeKey(BACKSPACE_CODE))
DELETE = FakeSpecialKey(FakeKey(DELETE_CODE))


class Clock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def events():
    return []


@pytest.fixture
def keys(events, clock):
    return KeyReducer(events.append, (BACKSPACE, DELETE), clock)


@pytest.fixture
def mouse(events, clock):
    return MouseReducer(events.append, clock)


def type_text(keys, clock, text):
    for char in text:
        key = FakeKey(vk=1000 + ord(char), char=char)  # not the code of a correction key
        keys.on_press(key)
        clock.now += 0.1
        keys.on_release(key)
        clock.now += 0.2


def test_typed_text_leaves_no_trace(keys, events, clock):
    typed = "secret-123"
    type_text(keys, clock, typed)
    dump = repr(events).encode() + pickle.dumps(events) + pickle.dumps(keys._held)

    assert len(events) == len(typed)
    for start in range(len(typed) - 3):
        assert typed[start : start + 4].encode() not in dump


def test_different_texts_give_the_same_events():
    results = []
    for text in ("secret-123", "aaaaaaaaaa"):
        clock, events = Clock(), []
        type_text(KeyReducer(events.append, (BACKSPACE, DELETE), clock), clock, text)
        results.append(events)
    assert results[0] == results[1]


def test_key_event_has_only_timing_and_class():
    assert KeyStroke.__slots__ == ("pressed_at", "released_at", "key_class")


@pytest.mark.parametrize(
    ("key", "expected"),
    [
        (BACKSPACE, KeyClass.CORRECTION),
        (DELETE, KeyClass.CORRECTION),
        (FakeSpecialKey(FakeKey(36)), KeyClass.OTHER),
        (FakeKey(0, "a"), KeyClass.OTHER),
        (FakeKey(None, "a"), KeyClass.OTHER),
        (None, KeyClass.OTHER),
    ],
)
def test_key_class(keys, events, key, expected):
    keys.on_press(key)
    keys.on_release(key)
    assert [event.key_class for event in events] == [expected]


def test_overlapping_keys_keep_their_own_times(keys, events, clock):
    a, b = FakeKey(1), FakeKey(2)
    keys.on_press(a)
    clock.now = 1000.1
    keys.on_press(b)
    clock.now = 1000.2
    keys.on_release(a)
    clock.now = 1000.3
    keys.on_release(b)
    assert [(e.pressed_at, e.released_at) for e in events] == [(1000.0, 1000.2), (1000.1, 1000.3)]


def test_held_key_counts_once(keys, events, clock):
    for _ in range(20):
        keys.on_press(FakeKey(1))
        clock.now += 0.03
    keys.on_release(FakeKey(1))
    assert len(events) == 1
    assert events[0].pressed_at == 1000.0


def test_shift_released_before_the_letter(keys, events):
    keys.on_press(FakeKey(1, "A"))
    keys.on_release(FakeKey(1, "a"))
    assert len(events) == 1
    assert not keys._held


def test_release_without_press_is_ignored(keys, events):
    keys.on_release(FakeKey(1))
    assert events == []


def test_clock_set_back_does_not_give_negative_dwell(keys, events, clock):
    keys.on_press(FakeKey(1))
    clock.now = 900.0
    keys.on_release(FakeKey(1))
    assert events[0].released_at == events[0].pressed_at


def test_fast_mouse_is_limited_to_100_moves_per_second(mouse, events, clock):
    for step in range(1000):
        clock.now = 1000 + step / 1000
        mouse.on_move(step, 0)
    assert 90 <= len(events) <= 100


def test_mouse_keeps_working_after_clock_is_set_back(mouse, events, clock):
    mouse.on_move(0, 0)
    clock.now = 500.0
    mouse.on_move(1, 1)
    assert len(events) == 2


def test_click_counts_once_and_scroll_is_recorded(mouse, events):
    mouse.on_click(1, 2, "left", True)
    mouse.on_click(1, 2, "left", False)
    mouse.on_scroll(1, 2, 0, -1)
    assert [event.action for event in events] == [MouseAction.CLICK, MouseAction.SCROLL]


def test_events_can_be_written_as_json_without_key_data(keys, events, clock):
    type_text(keys, clock, "ab")
    fields = [{name: getattr(event, name) for name in event.__slots__} for event in events]
    assert "a" not in [value for item in fields for value in item.values()]
    assert json.loads(json.dumps(fields))[0]["key_class"] == "other"


class FakeListener:
    IS_TRUSTED = False  # what pynput reports when Accessibility is off

    def __init__(self, **callbacks):
        self.running = False

    def start(self):
        self.running = True

    def wait(self):
        pass

    def stop(self):
        self.running = False

    def join(self, timeout):
        pass


@pytest.fixture
def fake_pynput(monkeypatch):
    keyboard = SimpleNamespace(
        Listener=FakeListener, Key=SimpleNamespace(backspace=BACKSPACE, delete=DELETE)
    )
    mouse = SimpleNamespace(Listener=FakeListener)
    pynput = SimpleNamespace(keyboard=keyboard, mouse=mouse)
    monkeypatch.setitem(sys.modules, "pynput", pynput)
    yield
    logging.getLogger("pynput").setLevel(logging.NOTSET)


@pytest.mark.parametrize("allowed", [True, False])
def test_warns_only_when_macos_blocks_input(fake_pynput, monkeypatch, caplog, allowed):
    monkeypatch.setattr(sys, "platform", "darwin")
    quartz = SimpleNamespace(CGPreflightListenEventAccess=lambda: allowed)
    monkeypatch.setitem(sys.modules, "Quartz", quartz)
    capture = InputCapture(lambda event: None)
    with caplog.at_level(logging.WARNING):
        capture.start()
    assert ("Input Monitoring" in caplog.text) is not allowed
    listeners = capture._listeners
    capture.stop()
    assert not any(listener.running for listener in listeners)


def test_other_systems_need_no_permission(monkeypatch):
    monkeypatch.setattr(sys, "platform", "win32")
    assert can_listen()
