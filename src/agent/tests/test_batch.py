from datetime import datetime

import pytest

from bond_agent.batch import save_window, sessions_and_breaks

USER = "u_8f3a2b1c9d0e"
MORNING = datetime(2026, 12, 28, 9, 0).timestamp()  # local time


def minutes(*ranges: tuple[int, int]) -> list[int]:
    return [m * 60 for start, end in ranges for m in range(start, end, 5)]


@pytest.mark.parametrize(
    ("starts", "expected"),
    [
        ([], ([], [])),
        (minutes((0, 5)), ([5], [])),
        (minutes((0, 50), (60, 90)), ([50, 30], [10])),  # the example of FR-07
        (minutes((0, 5), (10, 15)), ([5, 5], [5])),
    ],
)
def test_sessions_and_breaks(starts, expected):
    assert sessions_and_breaks(starts) == expected


def test_saved_batch_fits_the_schema(store, schema, make_window):
    assert save_window(store, USER, make_window(MORNING), now=MORNING + 300)
    batch = store.next_batch(USER)
    schema.validate(batch)
    assert batch["day"]["date"] == "2026-12-28"
    assert batch["windows"][0]["keys_per_min"] == 58.2


def test_day_summary_grows_and_starts_again_at_local_midnight(store, make_window):
    evening = datetime(2026, 12, 28, 23, 50).timestamp()
    days = []
    for start in (MORNING, evening, evening + 300, evening + 600):
        save_window(store, USER, make_window(start), now=start)
        batch = store.next_batch(USER)
        store.remove_batch(batch["batch_id"])
        days.append((batch["day"]["date"], batch["day"]["session_lengths_min"]))
    assert days == [
        ("2026-12-28", [5]),
        ("2026-12-28", [5, 5]),
        ("2026-12-28", [5, 10]),
        ("2026-12-29", [5]),
    ]


def test_the_same_window_is_not_saved_twice(store, make_window):
    assert save_window(store, USER, make_window(MORNING), now=1)
    assert not save_window(store, USER, make_window(MORNING), now=2)
    assert store.count_batches() == 1
