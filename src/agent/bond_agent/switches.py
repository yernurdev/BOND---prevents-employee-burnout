"""Counts changes of the active window (FR-05).

Only a number that the operating system gives to a window is compared. It stays in memory until
the next change. Titles and app names are never read (NFR-02).
"""

import sys
import time
from collections.abc import Callable

from bond_agent.events import Emit, WindowSwitch

ActiveWindow = Callable[[], int | None]


class SwitchCounter:
    """Call poll() about once a second. A window that was in front for less time can be missed."""

    def __init__(
        self,
        emit: Emit,
        active_window: ActiveWindow,
        clock: Callable[[], float] = time.time,
    ):
        self._emit = emit
        self._active_window = active_window
        self._clock = clock
        self._last: int | None = None

    def poll(self) -> None:
        current = self._active_window()
        if current is None:  # locked screen, or no window at all
            return
        if self._last is not None and current != self._last:
            self._emit(WindowSwitch(self._clock()))
        self._last = current


def find_active_window() -> ActiveWindow | None:
    """The function for this operating system. None where switches cannot be counted."""
    if sys.platform == "win32":
        return _windows()
    if sys.platform == "darwin":
        return _macos()
    return None


def _windows() -> ActiveWindow:
    import ctypes

    user32 = ctypes.WinDLL("user32")
    user32.GetForegroundWindow.restype = ctypes.c_void_p
    return user32.GetForegroundWindow  # c_void_p turns 0 into None


def _macos() -> ActiveWindow:
    import objc
    import Quartz

    options = Quartz.kCGWindowListOptionOnScreenOnly | Quartz.kCGWindowListExcludeDesktopElements

    def active_window() -> int | None:
        # The pool frees the list at once: the agent has no Cocoa event loop that would do it.
        with objc.autorelease_pool():
            windows = Quartz.CGWindowListCopyWindowInfo(options, Quartz.kCGNullWindowID) or ()
            for window in windows:  # from front to back
                # Layer 0 are normal windows. The menu bar, the Dock and notifications are above.
                if window[Quartz.kCGWindowLayer] == 0:
                    return int(window[Quartz.kCGWindowNumber])
        return None

    return active_window
