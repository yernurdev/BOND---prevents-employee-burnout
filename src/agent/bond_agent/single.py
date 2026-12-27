# only one agent per user: a second one would count every key twice

import sys
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import IO


class AlreadyRunning(Exception):
    pass


@contextmanager
def single(path: Path, wait_s: float = 0) -> Iterator[None]:
    """Waits up to wait_s for the other one to end.

    The system frees the lock when the process ends, also after a crash.
    """
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with path.open("a+b") as file:
        end = time.monotonic() + wait_s
        while not _lock(file):
            if time.monotonic() >= end:
                raise AlreadyRunning
            time.sleep(0.1)
        yield


def _lock(file: IO[bytes]) -> bool:
    try:
        if sys.platform == "win32":
            import msvcrt

            file.seek(0)
            msvcrt.locking(file.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        return False
    return True
