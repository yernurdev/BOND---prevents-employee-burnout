import logging
import sys
import threading

import pytest

from bond_agent.log import log, setup_logging

TYPED = "secret-123"


@pytest.fixture(autouse=True)
def restore_logging(monkeypatch):
    root = logging.getLogger()
    handlers, level = root.handlers[:], root.level
    monkeypatch.setattr(logging, "raiseExceptions", True)
    monkeypatch.setattr(sys, "excepthook", sys.excepthook)
    monkeypatch.setattr(threading, "excepthook", threading.excepthook)
    # Remove the pytest handlers for the test, so that setup_logging does not close them.
    root.handlers[:] = []
    yield
    root.handlers[:], root.level = handlers, level


def test_own_message_is_written(capsys):
    setup_logging(logging.DEBUG)
    log.info("agent started")
    assert "INFO bond_agent: agent started" in capsys.readouterr().err


def test_exception_text_is_hidden(capsys):
    setup_logging(logging.DEBUG)
    try:
        raise KeyError(TYPED)
    except KeyError:
        log.exception("listener failed")
    err = capsys.readouterr().err
    assert TYPED not in err
    assert "KeyError" in err
    assert "test_exception_text_is_hidden" in err


def test_chained_exception_text_is_hidden(capsys):
    setup_logging(logging.DEBUG)
    try:
        try:
            raise ValueError(TYPED)
        except ValueError as error:
            raise RuntimeError(TYPED) from error
    except RuntimeError:
        log.exception("listener failed")
    err = capsys.readouterr().err
    assert TYPED not in err
    assert "RuntimeError" in err


def test_library_message_is_hidden(capsys):
    setup_logging(logging.DEBUG)
    logging.getLogger("pynput.keyboard").warning("unknown key %s", TYPED)
    err = capsys.readouterr().err
    assert TYPED not in err
    assert "WARNING pynput.keyboard: message hidden" in err


def test_name_that_only_looks_like_ours_is_hidden(capsys):
    setup_logging(logging.DEBUG)
    logging.getLogger("bond_agent_plugin").warning(TYPED)
    err = capsys.readouterr().err
    assert TYPED not in err
    assert "bond_agent_plugin: message hidden" in err


def test_uncaught_exception_in_thread_is_hidden(capsys):
    setup_logging(logging.DEBUG)

    def fail():
        raise ValueError(TYPED)

    thread = threading.Thread(target=fail)
    thread.start()
    thread.join()
    err = capsys.readouterr().err
    assert TYPED not in err
    assert "uncaught exception" in err
    assert "ValueError" in err


def test_failed_write_does_not_print_the_message(capsys):
    setup_logging(logging.DEBUG)
    broken = logging.StreamHandler(stream=None)
    broken.stream = object()  # has no write(), so every record fails
    logging.getLogger().addHandler(broken)
    logging.getLogger("pynput").warning("unknown key %s", TYPED)
    assert TYPED not in capsys.readouterr().err
