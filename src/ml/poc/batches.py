"""Fake people and work days as batch files. Run: python -m poc.batches --users 5 --days 10"""

import argparse
import json
import uuid
from collections.abc import Iterator
from datetime import UTC, date, datetime, time, timedelta
from itertools import pairwise
from pathlib import Path

import numpy as np
from jsonschema import Draft202012Validator

from .config import GeneratorConfig
from .generator import Dataset, generate

SCHEMA = Path(__file__).parents[3] / "schemas" / "batch.v1.schema.json"
FIRST_DAY = date(2026, 1, 5)
WORK_STARTS = time(4, 0, tzinfo=UTC)  # 9:00 in Almaty
WINDOW_MIN = 5


def to_batch(data: Dataset, user: int, day: int, seed: int, first_day: date = FIRST_DAY) -> dict:
    """One day of one person, a single batch instead of one every 5 minutes."""
    rng = np.random.default_rng([seed, user, day])
    user_id = f"u_{seed:08x}{user:08x}"
    current = np.busday_offset(first_day, day, roll="forward").item()  # no weekends
    start = datetime.combine(current, WORK_STARTS)
    n = data.active_seconds.shape[2]
    away = _breaks(rng, n)

    rows = []
    # like in the agent: no input, no window
    for w in range(n):
        if w not in away and data.active_seconds[user, day, w] > 0:
            rows.append(_window(data, (user, day, w), _iso(start, w), rng))

    late = round(float(data.late_minutes[user, day]))
    late = min(late, (24 - WORK_STARTS.hour) * 60 - n * WINDOW_MIN)  # stay on the same day
    for i, minute in enumerate(range(0, late, WINDOW_MIN)):
        rows.append(_late_window(_iso(start, n + i), 60 * min(WINDOW_MIN, late - minute)))

    sessions, breaks = _sessions_and_breaks([row["start"] for row in rows])
    return {
        "batch_id": str(uuid.uuid5(uuid.NAMESPACE_OID, f"{user_id} {current}")),
        "pseudo_user_id": user_id,
        "schema_version": 1,
        "windows": rows,
        "day": {
            "date": current.isoformat(),
            "session_lengths_min": sessions,
            "break_lengths_min": breaks,
            "after_hours_min": late,
        },
    }


def _breaks(rng: np.random.Generator, n: int) -> set[int]:
    """Lunch in the middle of the day and a short break before and after it."""
    away: set[int] = set()
    for middle, shortest, longest in ((n // 4, 1, 3), (n // 2, 6, 12), (3 * n // 4, 1, 3)):
        first = middle + int(rng.integers(-4, 5))
        away |= set(range(first, first + int(rng.integers(shortest, longest + 1))))
    return away


def _window(
    data: Dataset, cell: tuple[int, int, int], start: str, rng: np.random.Generator
) -> dict:
    value = {name: float(values[cell]) for name, values in data.windows.items()}
    seconds = int(data.active_seconds[cell])
    share = min(seconds / 30, 1.0)  # a few seconds of input can't give a full window of keys
    return {
        "start": start,
        "active_seconds": seconds,
        "insufficient": seconds < 30,
        "outside_working_hours": False,
        "keys_per_min": round(value["keys_per_min"] * share, 2),
        "dwell_ms": {
            "mean": round(value["dwell_ms"], 1),
            "var": round(float(rng.uniform(10, 20)) ** 2, 1),
        },
        "flight_ms": {
            "mean": round(value["flight_ms"], 1),
            "var": round(float(rng.uniform(40, 80)) ** 2, 1),
        },
        "correction_rate": round(value["correction_rate"], 4),
        "mouse_events_per_min": round(float(rng.uniform(60, 220)) * share, 2),
        "mouse_speed_px_s": round(value["mouse_speed_px_s"], 1),
        "mouse_direction_changes": round(value["mouse_direction_changes"] * share),
        "window_switches": round(value["window_switches"] * share),
        "category_minutes": None,  # the agent has no categories yet
    }


def _late_window(start: str, seconds: int) -> dict:
    """After work only the active time is allowed (FR-44)."""
    return {
        "start": start,
        "active_seconds": seconds,
        "insufficient": seconds < 30,
        "outside_working_hours": True,
        "keys_per_min": None,
        "dwell_ms": None,
        "flight_ms": None,
        "correction_rate": None,
        "mouse_events_per_min": None,
        "mouse_speed_px_s": None,
        "mouse_direction_changes": None,
        "window_switches": None,
        "category_minutes": None,
    }


def _iso(start: datetime, window: int) -> str:
    return (start + timedelta(minutes=WINDOW_MIN * window)).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sessions_and_breaks(starts: list[str]) -> tuple[list[int], list[int]]:
    """Same rule as in the agent."""
    sessions, breaks = [WINDOW_MIN] if starts else [], []
    for previous, current in pairwise(datetime.fromisoformat(s) for s in starts):
        gap = int((current - previous).total_seconds()) // 60 - WINDOW_MIN
        if gap > 0:
            breaks.append(gap)
            sessions.append(WINDOW_MIN)
        else:
            sessions[-1] += WINDOW_MIN
    return sessions, breaks


def make_batches(users: int, days: int, seed: int, first_day: date = FIRST_DAY) -> Iterator[dict]:
    data = generate(GeneratorConfig(n_users=users, n_days=days), seed)
    for user in range(users):
        for day in range(days):
            yield to_batch(data, user, day, seed, first_day)


def _positive(text: str) -> int:
    number = int(text)
    if number < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return number


def _seed(text: str) -> int:
    number = int(text)
    if not 0 <= number < 2**32:
        raise argparse.ArgumentTypeError("must be from 0 to 4294967295")
    return number


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m poc.batches", description=__doc__)
    parser.add_argument("--users", type=_positive, default=5)
    parser.add_argument("--days", type=_positive, default=10, help="working days per person")
    parser.add_argument("--seed", type=_seed, default=1, help="same seed, same files")
    parser.add_argument("--start", type=date.fromisoformat, default=FIRST_DAY, help="YYYY-MM-DD")
    parser.add_argument("--out", type=Path, default=Path("generated"))
    args = parser.parse_args(argv)

    validator = Draft202012Validator(json.loads(SCHEMA.read_text(encoding="utf-8")))
    for batch in make_batches(args.users, args.days, args.seed, args.start):
        validator.validate(batch)
        folder = args.out / batch["pseudo_user_id"]
        folder.mkdir(parents=True, exist_ok=True)
        text = json.dumps(batch, indent=2) + "\n"
        (folder / f"{batch['day']['date']}.json").write_text(text, encoding="utf-8")
    total = args.users * args.days
    print(f"{total} batches of {args.users} people in {args.out}, all pass the schema")


if __name__ == "__main__":
    main()
