"""Command line entry point: python -m bond_agent"""

import argparse
import json
import os
import signal
import sys
import threading
import time
from collections import Counter
from pathlib import Path

from dotenv import find_dotenv, load_dotenv

from bond_agent import __version__
from bond_agent.aggregator import WindowAggregator
from bond_agent.capture import InputCapture
from bond_agent.events import InputEvent, KeyStroke
from bond_agent.log import log, setup_logging
from bond_agent.replay import ReplayError, read_events
from bond_agent.settings import Settings, SettingsError, load_settings


def run(settings: Settings, stop: threading.Event) -> None:
    """Keep the agent running until stop is set."""
    log.info("agent %s started, window %d s", __version__, settings.window_seconds)
    while not stop.wait(timeout=1):
        pass
    log.info("agent stopped")


def check_input(seconds: float, replay: Path | None, window_seconds: int) -> int:
    """Print event counts and window features to see that capture works. Nothing is stored."""
    counts: Counter[str] = Counter()
    aggregator = WindowAggregator(
        window_seconds, lambda window: _print(json.dumps(window.to_dict(), indent=2))
    )

    def count(event: InputEvent) -> None:
        counts[f"key {event.key_class}" if isinstance(event, KeyStroke) else event.action] += 1
        aggregator.add(event)

    if replay:
        try:
            with replay.open(encoding="utf-8") as lines:
                for event in read_events(lines):
                    count(event)
        except (OSError, ReplayError) as error:
            return _fail(f"cannot read {replay}: {error}")
    else:
        capture = InputCapture(count)
        capture.start()
        time.sleep(seconds)
        capture.stop()
    aggregator.flush()
    for name, number in sorted(counts.items()):
        _print(f"{name}: {number}")
    _print(f"total: {counts.total()}")
    return 0


def _print(text: str) -> None:
    sys.stdout.write(text + "\n")


def _fail(text: str) -> int:
    sys.stderr.write(f"bond-agent: {text}\n")
    return 2


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="bond-agent", description="BOND desktop agent")
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command")
    check = commands.add_parser("check-input", help="show event counts and features, store nothing")
    source = check.add_mutually_exclusive_group()
    source.add_argument("--seconds", type=float, default=10, help="how long to listen")
    source.add_argument("--replay", type=Path, help="read events from this file instead")
    args = parser.parse_args(argv)

    load_dotenv(find_dotenv(usecwd=True))
    try:
        settings = load_settings(os.environ)
    except SettingsError as error:
        return _fail(str(error))
    setup_logging(settings.log_level)

    if args.command == "check-input":
        return check_input(args.seconds, args.replay, settings.window_seconds)

    stop = threading.Event()
    for name in (signal.SIGINT, signal.SIGTERM):
        signal.signal(name, lambda *_: stop.set())
    run(settings, stop)
    return 0


if __name__ == "__main__":
    sys.exit(main())
