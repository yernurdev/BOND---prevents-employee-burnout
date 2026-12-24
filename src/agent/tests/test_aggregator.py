import gc
import threading
import weakref

import pytest

from bond_agent.aggregator import WindowAggregator
from bond_agent.events import KeyClass, KeyStroke

START = 1_700_000_100.0


def stroke(at):
    return KeyStroke(START + at, START + at, KeyClass.OTHER)


@pytest.fixture
def windows():
    return []


@pytest.fixture
def aggregator(windows):
    return WindowAggregator(300, windows.append)


def test_window_closes_when_its_time_is_over(aggregator, windows):
    aggregator.add(stroke(10))
    aggregator.tick(START + 299.9)
    assert windows == []
    aggregator.tick(START + 300)
    assert [w.start for w in windows] == [START]


def test_event_of_the_next_window_closes_the_current_one(aggregator, windows):
    aggregator.add(stroke(299))
    aggregator.add(stroke(300))
    aggregator.flush()
    assert [(w.start, w.keys_per_min) for w in windows] == [(START, 0.2), (START + 300, 0.2)]


def test_window_starts_on_a_fixed_mark(aggregator, windows):
    aggregator.add(stroke(123.4))
    aggregator.flush()
    assert windows[0].to_dict()["start"] == "2023-11-14T22:15:00Z"


def test_windows_without_input_are_skipped(aggregator, windows):
    aggregator.tick(START + 10_000)
    aggregator.add(stroke(0))
    aggregator.add(stroke(3000))
    aggregator.flush()
    aggregator.flush()
    assert [w.start for w in windows] == [START, START + 3000]


def test_late_event_does_not_open_the_window_again(aggregator, windows):
    aggregator.add(stroke(10))
    aggregator.tick(START + 300)
    aggregator.add(stroke(299.9))
    aggregator.flush()
    assert len(windows) == 1


def test_event_before_the_open_window_is_ignored(aggregator, windows):
    aggregator.add(stroke(600))
    aggregator.add(stroke(10))  # the system clock was set back
    aggregator.flush()
    assert [(w.start, w.keys_per_min) for w in windows] == [(START + 600, 0.2)]


def test_raw_events_are_dropped_with_the_window(aggregator):
    class TracedStroke(KeyStroke):  # slots classes have no weak references, a subclass does
        pass

    event = TracedStroke(START, START, KeyClass.OTHER)
    trace = weakref.ref(event)
    aggregator.add(event)
    del event
    assert trace() is not None
    aggregator.tick(START + 300)
    gc.collect()
    assert trace() is None


def test_events_from_two_threads_are_not_lost(aggregator, windows):
    def add_many():
        for i in range(5000):
            aggregator.add(stroke(i % 300))

    threads = [threading.Thread(target=add_many) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    aggregator.flush()
    assert windows[0].keys_per_min == 2000
