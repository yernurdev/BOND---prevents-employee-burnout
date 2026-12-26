# we only compare window ids, never titles or app names (NFR-02)

import sys
import time
from collections.abc import Callable

from bond_agent.events import Emit, WindowSwitch

ActiveWindow = Callable[[], int | None]


class SwitchCounter:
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
        if current is None:  # locked screen
            return
        if self._last is not None and current != self._last:
            self._emit(WindowSwitch(self._clock()))
        self._last = current


def find_active_window() -> ActiveWindow | None:
    if sys.platform == "win32":
        return _windows()
    if sys.platform == "darwin":
        return _macos()
    return None


def _windows() -> ActiveWindow:
    import ctypes

    user32 = ctypes.WinDLL("user32")
    user32.GetForegroundWindow.restype = ctypes.c_void_p
    return user32.GetForegroundWindow  # 0 becomes None


def _macos() -> ActiveWindow:
    import objc
    import Quartz

    options = Quartz.kCGWindowListOptionOnScreenOnly | Quartz.kCGWindowListExcludeDesktopElements

    def active_window() -> int | None:
        # no Cocoa loop here, so we free the list ourselves
        with objc.autorelease_pool():
            windows = Quartz.CGWindowListCopyWindowInfo(options, Quartz.kCGNullWindowID) or ()
            for window in windows:
                # layer 0 = normal windows, not the menu bar or Dock
                if window[Quartz.kCGWindowLayer] == 0:
                    return int(window[Quartz.kCGWindowNumber])
        return None

    return active_window
