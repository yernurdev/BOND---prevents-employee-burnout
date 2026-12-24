"""Live keyboard and mouse capture with pynput (FR-01).

The reducers turn pynput callbacks into the events of events.py. Callbacks run while the OS waits
for us, so they only build one small object and return (NFR-09).
"""

import logging
import sys
import time
from collections.abc import Callable, Collection, Hashable
from typing import Any

from bond_agent.events import Emit, KeyClass, KeyStroke, MouseAction, MouseEvent
from bond_agent.log import log

# Some mice report 1000 moves per second. 100 are enough for speed and direction, keep the result
# the same for every mouse and stay under the limit of the batch schema.
MIN_MOVE_INTERVAL_S = 0.01

Clock = Callable[[], float]


class KeyReducer:
    """Joins a press and its release into one KeyStroke without the key itself.

    To find the matching release, the code of a key is remembered while the key is held down.
    """

    def __init__(self, emit: Emit, correction_keys: Collection[Any], clock: Clock = time.time):
        self._emit = emit
        self._correction_codes = {_key_code(key) for key in correction_keys}
        self._clock = clock
        self._held: dict[Hashable, float] = {}

    def on_press(self, key: Any) -> None:
        # A held key repeats its press event. Only the first one counts.
        self._held.setdefault(_key_code(key), self._clock())

    def on_release(self, key: Any) -> None:
        code = _key_code(key)
        pressed_at = self._held.pop(code, None)
        if pressed_at is None:  # pressed before the capture started
            return
        key_class = KeyClass.CORRECTION if code in self._correction_codes else KeyClass.OTHER
        self._emit(KeyStroke(pressed_at, max(self._clock(), pressed_at), key_class))

    def reset(self) -> None:
        self._held.clear()


class MouseReducer:
    def __init__(self, emit: Emit, clock: Clock = time.time):
        self._emit = emit
        self._clock = clock
        self._last_at = {MouseAction.MOVE: 0.0, MouseAction.SCROLL: 0.0}

    def on_move(self, x: float, y: float) -> None:
        self._emit_limited(MouseAction.MOVE, x, y)

    def on_scroll(self, x: float, y: float, _dx: float, _dy: float) -> None:
        self._emit_limited(MouseAction.SCROLL, x, y)

    def on_click(self, x: float, y: float, _button: Any, pressed: bool) -> None:
        if pressed:
            self._emit(MouseEvent(self._clock(), MouseAction.CLICK, x, y))

    def _emit_limited(self, action: MouseAction, x: float, y: float) -> None:
        now = self._clock()
        # abs(): after the system clock is set back, events must not stop until it catches up.
        if abs(now - self._last_at[action]) >= MIN_MOVE_INTERVAL_S:
            self._last_at[action] = now
            self._emit(MouseEvent(now, action, x, y))


class InputCapture:
    """Listens to the keyboard and mouse between start() and stop()."""

    def __init__(self, emit: Emit):
        self._emit = emit
        self._listeners: list[Any] = []

    def start(self) -> None:
        # Imported here because pynput needs a desktop session: replay and tests work without one.
        from pynput import keyboard, mouse

        if self._listeners:
            return
        # pynput warns when Accessibility is off, but reading input does not need it.
        logging.getLogger("pynput").setLevel(logging.ERROR)
        keys = KeyReducer(self._emit, (keyboard.Key.backspace, keyboard.Key.delete))
        moves = MouseReducer(self._emit)
        self._listeners = [
            keyboard.Listener(on_press=keys.on_press, on_release=keys.on_release),
            mouse.Listener(
                on_move=moves.on_move, on_click=moves.on_click, on_scroll=moves.on_scroll
            ),
        ]
        for listener in self._listeners:
            listener.start()
            listener.wait()
        if not can_listen():
            log.warning(
                "macOS blocks input events: allow this app in System Settings > "
                "Privacy & Security > Input Monitoring"
            )

    def stop(self) -> None:
        for listener in self._listeners:
            listener.stop()
        for listener in self._listeners:
            listener.join(timeout=2)
        self._listeners = []


def can_listen() -> bool:
    """False when macOS does not let this app read input events."""
    if sys.platform != "darwin":
        return True
    from Quartz import CGPreflightListenEventAccess

    return bool(CGPreflightListenEventAccess())


def _key_code(key: Any) -> Hashable:
    """A value that is the same for the press and the release of one physical key.

    The character is not: with Shift released in between, "A" goes down and "a" comes up.
    """
    code = getattr(getattr(key, "value", key), "vk", None)
    return key if code is None else code
