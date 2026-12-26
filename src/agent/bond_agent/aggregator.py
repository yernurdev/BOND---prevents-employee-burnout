"""Collects raw events for the current window and turns them into features (FR-09)."""

import threading
from collections.abc import Callable

from bond_agent.events import InputEvent, WindowSwitch
from bond_agent.features import WindowFeatures, compute_features


class WindowAggregator:
    """Closes a window when its time is over and drops the raw events of that window.

    Windows start on fixed UTC marks: 10:00, 10:05 and so on. A window without any input is
    skipped. add() is called from the listener threads, tick() from the main thread.
    """

    def __init__(
        self,
        window_seconds: int,
        on_window: Callable[[WindowFeatures], None],
        count_switches: bool = True,
    ):
        self._window_seconds = window_seconds
        self._on_window = on_window
        self._count_switches = count_switches
        self._lock = threading.Lock()
        self._start: float | None = None
        self._closed_until = 0.0
        self._events: list[InputEvent] = []

    def add(self, event: InputEvent) -> None:
        with self._lock:
            if event.at < max(self._closed_until, self._start or 0.0):
                return  # came late: its window is already closed and must not appear twice
            start = event.at - event.at % self._window_seconds
            closed = self._take() if self._start is not None and start > self._start else None
            self._start = start
            self._events.append(event)
        self._finish(closed)

    def tick(self, now: float) -> None:
        """Close the window if it is over. Call this about once a second."""
        with self._lock:
            over = self._start is not None and now >= self._start + self._window_seconds
            closed = self._take() if over else None
        self._finish(closed)

    def flush(self) -> None:
        """Close the current window now, for example when the agent stops."""
        with self._lock:
            closed = self._take() if self._start is not None else None
        self._finish(closed)

    def _take(self) -> tuple[float, list[InputEvent]]:
        assert self._start is not None
        closed = (self._start, self._events)
        self._closed_until = self._start + self._window_seconds
        self._start, self._events = None, []
        return closed

    def _finish(self, closed: tuple[float, list[InputEvent]] | None) -> None:
        if closed is None:
            return
        start, events = closed
        if all(isinstance(event, WindowSwitch) for event in events):
            return  # nobody used the keyboard or mouse
        self._on_window(compute_features(events, start, self._window_seconds, self._count_switches))
