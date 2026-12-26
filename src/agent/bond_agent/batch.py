import uuid
from collections.abc import Sequence
from datetime import datetime, time, timedelta
from itertools import pairwise
from typing import Any

from bond_agent.features import WindowFeatures
from bond_agent.store import Store

WINDOW_SECONDS = 300  # the schema wants exactly 5 min


def save_window(store: Store, user_id: str, window: WindowFeatures, now: float) -> bool:
    start = int(window.start)
    since, until = _local_day(start)
    starts = store.active_windows(user_id, since, until)
    if start in starts:  # restarted mid-window, the server keeps the first one anyway
        return False
    store.add_batch(build_batch(user_id, window, [*starts, start]), [start], now)
    return True


def build_batch(user_id: str, window: WindowFeatures, starts: Sequence[int]) -> dict[str, Any]:
    sessions, breaks = sessions_and_breaks(starts)
    return {
        "batch_id": str(uuid.uuid4()),
        "pseudo_user_id": user_id,
        "schema_version": 1,
        "windows": [
            window.to_dict()
            | {
                # TODO: working hours (FR-08, FR-44)
                "outside_working_hours": False,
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
    day = datetime.fromtimestamp(at).date()
    midnight = datetime.combine(day, time.min)
    return midnight.timestamp(), (midnight + timedelta(days=1)).timestamp()
