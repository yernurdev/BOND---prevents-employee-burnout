"""Features of one window, computed from raw events (FR-02, FR-03, FR-04, FR-10).

Field names and units are the ones of the batch schema. A feature without data is None.
"""

import math
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from itertools import pairwise
from statistics import fmean, pvariance
from typing import Any

from bond_agent.events import InputEvent, KeyClass, KeyStroke, MouseAction, MouseEvent, WindowSwitch

MIN_ACTIVE_SECONDS = 30  # FR-10

# A longer gap between keys is a pause to think or read, not typing rhythm.
MAX_FLIGHT_S = 2.0
# A key held longer is a modifier or a game key, not a normal key press.
MAX_DWELL_S = 2.0
# After a longer gap the mouse was standing still, and a new movement starts.
MAX_MOVE_GAP_S = 0.5
# Faster than a hand can move the mouse: a program has put the cursor in another place.
MAX_SPEED_PX_S = 50_000.0
# Shorter steps are hand tremor and rounding to whole pixels.
MIN_STEP_PX = 5.0
# A turn sharper than this is a direction change.
MIN_TURN_DEG = 45.0


@dataclass(frozen=True, slots=True)
class MeanVar:
    mean: float
    var: float


@dataclass(frozen=True, slots=True)
class WindowFeatures:
    start: float
    active_seconds: int
    insufficient: bool
    keys_per_min: float
    dwell_ms: MeanVar | None
    flight_ms: MeanVar | None
    correction_rate: float
    mouse_events_per_min: float
    mouse_speed_px_s: float
    mouse_direction_changes: int
    window_switches: int | None  # None: they cannot be counted on this system

    def to_dict(self) -> dict[str, Any]:
        start = datetime.fromtimestamp(self.start, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
        return {**asdict(self), "start": start}


def compute_features(
    events: Sequence[InputEvent],
    start: float,
    window_seconds: int,
    count_switches: bool = True,
) -> WindowFeatures:
    switches = sum(isinstance(e, WindowSwitch) for e in events)
    # A window can also change without the user, so a switch is not activity.
    events = [e for e in events if not isinstance(e, WindowSwitch)]
    strokes = sorted((e for e in events if isinstance(e, KeyStroke)), key=lambda s: s.pressed_at)
    mouse = sorted((e for e in events if isinstance(e, MouseEvent)), key=lambda m: m.at)
    minutes = window_seconds / 60
    active = _active_seconds(events, start, window_seconds)
    corrections = sum(s.key_class is KeyClass.CORRECTION for s in strokes)
    speed, turns = _movement([m for m in mouse if m.action is MouseAction.MOVE])

    return WindowFeatures(
        start=start,
        active_seconds=active,
        insufficient=active < MIN_ACTIVE_SECONDS,
        keys_per_min=round(len(strokes) / minutes, 2),
        dwell_ms=_mean_var_ms(_dwell_times(strokes)),
        flight_ms=_mean_var_ms(_flight_times(strokes)),
        correction_rate=round(corrections / len(strokes), 4) if strokes else 0.0,
        mouse_events_per_min=round(len(mouse) / minutes, 2),
        mouse_speed_px_s=round(speed, 1),
        mouse_direction_changes=turns,
        window_switches=switches if count_switches else None,
    )


def _active_seconds(events: Sequence[InputEvent], start: float, window_seconds: int) -> int:
    """Number of seconds of the window with at least one press, release or mouse event."""
    seconds = {math.floor(event.at - start) for event in events}
    seconds |= {math.floor(e.pressed_at - start) for e in events if isinstance(e, KeyStroke)}
    return sum(0 <= second < window_seconds for second in seconds)


def _dwell_times(strokes: Sequence[KeyStroke]) -> list[float]:
    times = (s.released_at - s.pressed_at for s in strokes)
    return [t for t in times if t <= MAX_DWELL_S]


def _flight_times(strokes: Sequence[KeyStroke]) -> list[float]:
    """Time from the release of a key to the press of the next one.

    Fast typists press the next key before releasing the last one. That counts as 0.
    """
    times = (max(0.0, b.pressed_at - a.released_at) for a, b in pairwise(strokes))
    return [t for t in times if t <= MAX_FLIGHT_S]


def _mean_var_ms(seconds: Sequence[float]) -> MeanVar | None:
    if not seconds:
        return None
    values = [s * 1000 for s in seconds]
    return MeanVar(round(fmean(values), 1), round(pvariance(values), 1))


def _movement(moves: Sequence[MouseEvent]) -> tuple[float, int]:
    """Mean speed while the mouse is moving, and the number of direction changes."""
    distance = duration = 0.0
    turns = 0
    direction: float | None = None
    anchor: MouseEvent | None = None  # where the current step began

    for previous, current in pairwise(moves):
        gap = current.at - previous.at
        step = math.dist((previous.x, previous.y), (current.x, current.y))
        if gap > MAX_MOVE_GAP_S or step > gap * MAX_SPEED_PX_S:
            direction = anchor = None
            continue
        distance += step
        duration += gap

        anchor = anchor or previous
        dx, dy = current.x - anchor.x, current.y - anchor.y
        if math.hypot(dx, dy) < MIN_STEP_PX:
            continue
        new_direction = math.degrees(math.atan2(dy, dx))
        if direction is not None and _angle_between(direction, new_direction) > MIN_TURN_DEG:
            turns += 1
        direction, anchor = new_direction, current

    return (distance / duration if duration else 0.0), turns


def _angle_between(a: float, b: float) -> float:
    return abs((b - a + 180) % 360 - 180)
