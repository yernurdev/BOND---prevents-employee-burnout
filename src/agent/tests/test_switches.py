import sys

import pytest

from bond_agent.aggregator import WindowAggregator
from bond_agent.events import KeyClass, KeyStroke, WindowSwitch
from bond_agent.switches import SwitchCounter, find_active_window


def count(*windows):
    events = []
    values = iter(windows)
    counter = SwitchCounter(events.append, lambda: next(values), clock=lambda: 5.0)
    for _ in windows:
        counter.poll()
    return events


def test_12_changes_are_12_switches_in_the_window():
    """The acceptance criterion of FR-05."""
    switches = count(*[1, 2] * 6, 1)
    closed = []
    aggregator = WindowAggregator(300, closed.append)
    aggregator.add(KeyStroke(1, 1.1, KeyClass.OTHER))
    for event in switches:
        aggregator.add(event)
    aggregator.flush()
    assert closed[0].window_switches == 12


def test_the_first_window_and_the_same_window_are_not_switches():
    assert count(1, 1, 1) == []


def test_no_active_window_is_not_a_switch():
    assert count(1, None, 1) == []
    assert count(None, 1, None, 2) == [WindowSwitch(5.0)]


def test_switches_alone_are_not_activity():
    """A program can change the window while the user is away: that is still a break."""
    closed = []
    aggregator = WindowAggregator(300, closed.append)
    aggregator.add(WindowSwitch(10))
    aggregator.flush()
    assert closed == []
    aggregator.add(KeyStroke(301, 301.1, KeyClass.OTHER))
    aggregator.add(WindowSwitch(350))
    aggregator.flush()
    assert closed[0].active_seconds == 1


def test_not_counted_is_none_and_not_zero():
    closed = []
    aggregator = WindowAggregator(300, closed.append, count_switches=False)
    aggregator.add(KeyStroke(1, 1.1, KeyClass.OTHER))
    aggregator.flush()
    assert closed[0].window_switches is None


@pytest.mark.skipif(sys.platform not in ("win32", "darwin"), reason="not supported")
def test_the_system_answers():
    window = find_active_window()()
    assert window is None or isinstance(window, int)


def test_not_supported_system(monkeypatch):
    monkeypatch.setattr(sys, "platform", "linux")
    assert find_active_window() is None
