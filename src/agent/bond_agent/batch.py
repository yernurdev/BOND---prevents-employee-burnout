"""Builds the batch that is sent to the server, in the format of schemas/batch.v1.schema.json."""

import uuid
from collections.abc import Sequence
from datetime import datetime, time, timedelta
from itertools import pairwise
from typing import Any

from bond_agent.features import WindowFeatures
from bond_agent.store import Store

WINDOW_SECONDS = 300  # the schema allows no other length


def save_window(store: Store, user_id: str, window: WindowFeatures, now: float) -> bool:
    """Put a closed window in the queue. False if this window is already there.

    That happens after a restart inside the same 5 minutes. The server keeps the first version of
    a window, so the second one is not sent.
    """
    start = int(window.start)
    since, until = _local_day(start)
    starts = store.active_windows(user_id, since, until)
    if start in starts:
        return False
    store.add_batch(build_batch(user_id, window, [*starts, start]), [start], now)
    return True


def build_batch(user_id: str, window: WindowFeatures, starts: Sequence[int]) -> dict[str, Any]:
    """starts are the active windows of the same local day so far, including this one."""
    sessions, breaks = sessions_and_breaks(starts)
    return {
        "batch_id": str(uuid.uuid4()),
        "pseudo_user_id": user_id,
        "schema_version": 1,
        "windows": [
            window.to_dict()
            | {
                # Working hours are not in the settings yet (FR-08, FR-44).
                "outside_working_hours": False,
                # null: the signal is not collected (FR-05, FR-06).
                "window_switches": None,
                "category_minutes": None,
            }
        ],
        "day": {
            "date": datetime.fromtimestamp(window.start).date().isoformat(),
            "session_lengths_min": sessions,
            "break_lengths_min": breaks,
            "after_hours_min": 0,
        },
    }


def sessions_and_breaks(starts: Sequence[int]) -> tuple[list[int], list[int]]:
    """Lengths in minutes. At least one window without any input in between is a break (FR-07)."""
    ordered = sorted(starts)
    if not ordered:
        return [], []
    window = WINDOW_SECONDS // 60
    sessions, breaks = [window], []
    for previous, current in pairwise(ordered):
        gap = (current - previous) // 60 - window
        if gap > 0:
            breaks.append(gap)
            sessions.append(window)
        else:
            sessions[-1] += window
    return sessions, breaks


def _local_day(at: float) -> tuple[float, float]:
    """Unix time of the local midnight before and after."""
    day = datetime.fromtimestamp(at).date()
    midnight = datetime.combine(day, time.min)
    return midnight.timestamp(), (midnight + timedelta(days=1)).timestamp()
