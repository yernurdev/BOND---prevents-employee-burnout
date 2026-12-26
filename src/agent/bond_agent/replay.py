"""Reads input events from a file instead of the keyboard and mouse.

Tests and demos use it to get the same result on every run. The file has one JSON object per line:

    {"type": "key", "pressed_at": 0.0, "released_at": 0.1, "key_class": "other"}
    {"type": "mouse", "at": 0.5, "action": "move", "x": 10, "y": 20}
    {"type": "switch", "at": 0.7}
"""

import json
from collections.abc import Iterable, Iterator
from typing import Any

from bond_agent.events import InputEvent, KeyClass, KeyStroke, MouseAction, MouseEvent, WindowSwitch

KEY_FIELDS = {"type", "pressed_at", "released_at", "key_class"}
MOUSE_FIELDS = {"type", "at", "action", "x", "y"}
SWITCH_FIELDS = {"type", "at"}


class ReplayError(ValueError):
    """A line of the replay file is not a valid event."""


def read_events(lines: Iterable[str]) -> Iterator[InputEvent]:
    for number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            event = _parse(json.loads(line))
        except (ValueError, TypeError, KeyError):
            # The line itself is not shown: it could hold something that must not be logged.
            raise ReplayError(f"line {number} is not a valid event") from None
        yield event


def _parse(data: dict[str, Any]) -> InputEvent:
    kind = data["type"]
    if kind == "key" and data.keys() == KEY_FIELDS:
        stroke = KeyStroke(
            float(data["pressed_at"]), float(data["released_at"]), KeyClass(data["key_class"])
        )
        if stroke.released_at < stroke.pressed_at:
            raise ValueError("released before pressed")
        return stroke
    if kind == "mouse" and data.keys() == MOUSE_FIELDS:
        return MouseEvent(
            float(data["at"]), MouseAction(data["action"]), float(data["x"]), float(data["y"])
        )
    if kind == "switch" and data.keys() == SWITCH_FIELDS:
        return WindowSwitch(float(data["at"]))
    raise ValueError("unknown event")
