"""Raw input events. They live only in memory and only until the current window closes (FR-09).

There is no field for a character or a key code, so no later step can store or send one (FR-01).
Times are Unix time in seconds.
"""

from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum


class KeyClass(StrEnum):
    CORRECTION = "correction"
    OTHER = "other"


class MouseAction(StrEnum):
    MOVE = "move"
    CLICK = "click"
    SCROLL = "scroll"


@dataclass(frozen=True, slots=True)
class KeyStroke:
    """One key press together with its release."""

    pressed_at: float
    released_at: float
    key_class: KeyClass

    @property
    def at(self) -> float:
        """The moment the event became known, which is the release."""
        return self.released_at


@dataclass(frozen=True, slots=True)
class MouseEvent:
    at: float
    action: MouseAction
    x: float
    y: float


@dataclass(frozen=True, slots=True)
class WindowSwitch:
    """Another window became active. There is no field that says which one (FR-05)."""

    at: float


InputEvent = KeyStroke | MouseEvent | WindowSwitch
Emit = Callable[[InputEvent], None]
