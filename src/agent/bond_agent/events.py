# no field for a character or key code on purpose, so nothing can leak it (FR-01)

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
    pressed_at: float
    released_at: float
    key_class: KeyClass

    @property
    def at(self) -> float:
        # we know about the key only when it is released
        return self.released_at


@dataclass(frozen=True, slots=True)
class MouseEvent:
    at: float
    action: MouseAction
    x: float
    y: float


@dataclass(frozen=True, slots=True)
class WindowSwitch:
    at: float


InputEvent = KeyStroke | MouseEvent | WindowSwitch
Emit = Callable[[InputEvent], None]
