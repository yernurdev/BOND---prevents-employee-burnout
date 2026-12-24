"""Command line entry point: python -m bond_agent"""

import argparse
import os
import signal
import sys
import threading

from dotenv import find_dotenv, load_dotenv

from bond_agent import __version__
from bond_agent.log import log, setup_logging
from bond_agent.settings import Settings, SettingsError, load_settings


def run(settings: Settings, stop: threading.Event) -> None:
    """Keep the agent running until stop is set."""
    log.info("agent %s started, window %d s", __version__, settings.window_seconds)
    while not stop.wait(timeout=1):
        pass
    log.info("agent stopped")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="bond-agent", description="BOND desktop agent")
    parser.add_argument("--version", action="version", version=__version__)
    parser.parse_args(argv)

    load_dotenv(find_dotenv(usecwd=True))
    try:
        settings = load_settings(os.environ)
    except SettingsError as error:
        print(f"bond-agent: {error}", file=sys.stderr)  # noqa: T201
        return 2
    setup_logging(settings.log_level)

    stop = threading.Event()
    for name in (signal.SIGINT, signal.SIGTERM):
        signal.signal(name, lambda *_: stop.set())
    run(settings, stop)
    return 0


if __name__ == "__main__":
    sys.exit(main())
