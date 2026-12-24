"""Logging that cannot leak typed text (NFR-01).

Our own messages are written by us and never include input. Two other sources could include it:
messages of third-party libraries and the text of exceptions, for example a KeyError with a key
in it. Both are replaced: a library message by its source, an exception by its type and place.
"""

import logging
import sys
import threading
import traceback

LOGGER_NAME = "bond_agent"
FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"

log = logging.getLogger(LOGGER_NAME)


class SafeFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        safe = logging.makeLogRecord(record.__dict__)
        safe.exc_text = None
        safe.stack_info = None
        if not _is_ours(record.name):
            safe.msg = f"message hidden ({record.module}:{record.lineno})"
            safe.args = None
        return super().format(safe)

    def formatException(self, ei) -> str:  # noqa: N802 (name from logging.Formatter)
        exc_type, _, tb = ei
        frames = traceback.extract_tb(tb)
        lines = [f"  at {f.name} ({f.filename}:{f.lineno})" for f in frames]
        return "\n".join([exc_type.__name__ if exc_type else "Exception", *lines])


def _is_ours(name: str) -> bool:
    return name == LOGGER_NAME or name.startswith(LOGGER_NAME + ".")


def setup_logging(level: int) -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(SafeFormatter(FORMAT))
    logging.basicConfig(level=logging.WARNING, handlers=[handler], force=True)
    log.setLevel(level)
    # When a write fails, logging would print the original message with its arguments.
    logging.raiseExceptions = False

    # Without these hooks Python prints uncaught exceptions with their full text.
    sys.excepthook = _log_uncaught
    threading.excepthook = lambda args: _log_uncaught(
        args.exc_type, args.exc_value, args.exc_traceback
    )


def _log_uncaught(exc_type, exc_value, exc_traceback) -> None:
    if issubclass(exc_type, KeyboardInterrupt):
        return
    log.critical("uncaught exception", exc_info=(exc_type, exc_value, exc_traceback))
