"""Command line entry point: python -m bond_agent"""

import argparse
import getpass
import json
import os
import signal
import sys
import threading
import time
from collections import Counter
from pathlib import Path

from dotenv import find_dotenv, load_dotenv

from bond_agent import __version__, agent, consent
from bond_agent.aggregator import WindowAggregator
from bond_agent.batch import WINDOW_SECONDS
from bond_agent.capture import InputCapture
from bond_agent.client import GatewayClient, SignInError
from bond_agent.events import InputEvent, KeyStroke, MouseEvent
from bond_agent.log import setup_logging
from bond_agent.replay import ReplayError, read_events
from bond_agent.settings import Settings, SettingsError, load_settings
from bond_agent.store import Store
from bond_agent.switches import SwitchCounter, find_active_window


def run(settings: Settings) -> int:
    if settings.window_seconds != WINDOW_SECONDS:
        return _fail(f"AGENT_BATCH_INTERVAL_SECONDS must be {WINDOW_SECONDS} to send batches")
    store = Store(settings.data_dir / "agent.db")
    try:
        if not consent.is_given(store):  # before the password: there is nothing to sign in for
            return _fail("nothing is collected without your consent: bond-agent consent")
        client = GatewayClient(settings.gateway_url, *_ask_account(settings))
        stop = threading.Event()
        for name in (signal.SIGINT, signal.SIGTERM):  # not earlier: Ctrl+C works in the questions
            signal.signal(name, lambda *_: stop.set())
        try:
            agent.run(store, client, stop)
        finally:
            client.close()
    except agent.AgentError as error:
        return _fail(str(error))
    except EOFError:
        return _fail("cannot ask for the account here: set AGENT_EMAIL and AGENT_PASSWORD")
    except SignInError:
        return _fail("the server does not accept this e-mail and password")
    finally:
        store.close()
    return 0


def _ask_account(settings: Settings) -> tuple[str, str]:
    return (
        settings.email or input("E-mail: ").strip(),
        settings.password or getpass.getpass("Password: "),
    )


def ask_consent(settings: Settings, withdraw: bool) -> int:
    store = Store(settings.data_dir / "agent.db")
    try:
        if withdraw:
            consent.withdraw(store)
            _print("Consent is withdrawn. Collection stops and data that was not sent is deleted.")
            return 0
        if consent.is_given(store):
            _print("You have already agreed. To stop: bond-agent consent --withdraw")
            return 0
        _print(consent.TEXT)
        if _read_line("Do you agree? Type yes or no: ").strip().lower() != "yes":
            _print("Nothing will be collected.")
            return 1
        consent.give(store)
        _print("Thank you. Start the agent: bond-agent")
        return 0
    finally:
        store.close()


def check_input(seconds: float, replay: Path | None, window_seconds: int) -> int:
    """Print event counts and window features to see that capture works. Nothing is stored."""
    counts: Counter[str] = Counter()
    aggregator = WindowAggregator(
        window_seconds, lambda window: _print(json.dumps(window.to_dict(), indent=2))
    )

    def count(event: InputEvent) -> None:
        if isinstance(event, KeyStroke):
            counts[f"key {event.key_class}"] += 1
        elif isinstance(event, MouseEvent):
            counts[event.action] += 1
        else:
            counts["window switch"] += 1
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
        active_window = find_active_window()
        switches = SwitchCounter(count, active_window) if active_window else None
        end = time.monotonic() + seconds
        while (left := end - time.monotonic()) > 0:
            if switches:
                switches.poll()
            time.sleep(min(left, 1))
        capture.stop()
    aggregator.flush()
    for name, number in sorted(counts.items()):
        _print(f"{name}: {number}")
    _print(f"total: {counts.total()}")
    return 0


def _read_line(question: str) -> str:
    try:
        return input(question)
    except EOFError:  # no terminal: silence is not consent
        return ""


def _print(text: str) -> None:
    sys.stdout.write(text + "\n")


def _fail(text: str) -> int:
    sys.stderr.write(f"bond-agent: {text}\n")
    return 2


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="bond-agent", description="BOND desktop agent")
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command")
    agree = commands.add_parser("consent", help="read what is collected and agree")
    agree.add_argument("--withdraw", action="store_true", help="stop and delete unsent data")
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

    if args.command == "consent":
        return ask_consent(settings, args.withdraw)
    if args.command == "check-input":
        return check_input(args.seconds, args.replay, settings.window_seconds)

    return run(settings)


if __name__ == "__main__":
    sys.exit(main())
