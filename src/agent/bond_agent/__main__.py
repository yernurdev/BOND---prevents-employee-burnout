import argparse
import json
import os
import signal
import sys
import threading
import time
from collections import Counter
from collections.abc import Callable
from contextlib import ExitStack
from pathlib import Path

from dotenv import find_dotenv, load_dotenv

from bond_agent import __version__, agent, consent, link, startlink
from bond_agent.aggregator import WindowAggregator
from bond_agent.batch import WINDOW_SECONDS
from bond_agent.capture import InputCapture
from bond_agent.client import GatewayClient, SignInError
from bond_agent.events import InputEvent, KeyStroke, MouseEvent
from bond_agent.log import setup_logging
from bond_agent.replay import ReplayError, read_events
from bond_agent.settings import Settings, SettingsError, load_settings
from bond_agent.single import AlreadyRunning, single
from bond_agent.store import Store
from bond_agent.switches import SwitchCounter, find_active_window

STOP_WAIT_S = 20  # a running agent may still be sending a batch


def run(settings: Settings, user: str | None = None) -> int:
    """user: who pressed the button in the dashboard. Another account needs its own consent."""
    if settings.window_seconds != WINDOW_SECONDS:
        return _fail(f"AGENT_BATCH_INTERVAL_SECONDS must be {WINDOW_SECONDS} to send batches")
    with ExitStack() as held:
        return _run(settings, user, held)


def _run(settings: Settings, user: str | None, held: ExitStack) -> int:
    lock = settings.data_dir / "agent.lock"
    locked = False

    def take_over() -> None:
        if not locked:
            consent.suspend(store)
            held.enter_context(single(lock, STOP_WAIT_S))

    stop = threading.Event()
    for name in (signal.SIGINT, signal.SIGTERM):
        signal.signal(name, lambda *_: stop.set())
    store = Store(settings.data_dir / "agent.db")
    client = GatewayClient(settings.gateway_url)
    try:
        if link.is_linked(store) and user in (None, store.get("user_id")):
            held.enter_context(single(lock))
            locked = True
            client.use_device(store.get("device_token") or "")
            try:
                return _collect(store, client, stop)
            except SignInError:
                pass  # the server doesn't know this computer anymore
        link.connect(store, client, stop, _print, take_over=take_over)
        return _collect(store, client, stop)
    except AlreadyRunning:
        return _fail("BOND is already running, look for its other window")
    except (agent.AgentError, link.NotConnected) as error:
        return 0 if stop.is_set() else _fail(str(error))
    except SignInError:
        return _fail("the server refused this computer, start BOND again")
    finally:
        client.close()
        store.close()


def _collect(store: Store, client: GatewayClient, stop: threading.Event) -> int:
    _print("Starting BOND. Keep this window open, Ctrl+C stops it.")
    agent.run(store, client, stop)
    return 0


def open_from_link(url: str) -> int:
    """Start from the dashboard: the folder is random and the window closes at the end."""
    os.chdir(Path(__file__).resolve().parents[1])  # .env is searched from here
    code = 1
    try:
        user = startlink.asked_user(url)
        code = _start(lambda settings: run(settings, user))
    except startlink.WrongLink:
        code = _fail("this link is not from the BOND dashboard")
    finally:
        if code:
            input("Press Enter to close this window")
    return code


def change_link(register: bool) -> int:
    if sys.platform != "win32":
        return _fail("the start button of the dashboard works only on Windows")
    if register:
        startlink.register()
        _print("Done: the button Start BOND in the dashboard now starts the agent.")
    else:
        startlink.unregister()
        _print("Done: the dashboard can no longer start the agent.")
    return 0


def withdraw(settings: Settings) -> int:
    store = Store(settings.data_dir / "agent.db")
    try:
        consent.withdraw(store)
    finally:
        store.close()
    _print("Consent is withdrawn. Collection stops and data that was not sent is deleted.")
    return 0


def check_input(seconds: float, replay: Path | None, window_seconds: int) -> int:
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


def _print(text: str) -> None:
    sys.stdout.write(text + "\n")
    sys.stdout.flush()


def _fail(text: str) -> int:
    sys.stderr.write(f"bond-agent: {text}\n")
    return 2


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="bond-agent", description="BOND desktop agent")
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("withdraw", help="take back the consent and delete unsent data")
    commands.add_parser("register-link", help="let the dashboard start the agent (Windows)")
    commands.add_parser("unregister-link", help="undo register-link")
    opened = commands.add_parser("open", help="used by the button in the dashboard")
    opened.add_argument("url", nargs="?", default="bond://start")
    check = commands.add_parser("check-input", help="show event counts and features, store nothing")
    source = check.add_mutually_exclusive_group()
    source.add_argument("--seconds", type=float, default=10, help="how long to listen")
    source.add_argument("--replay", type=Path, help="read events from this file instead")
    args = parser.parse_args(argv)

    if args.command == "open":
        return open_from_link(args.url)
    if args.command in ("register-link", "unregister-link"):
        return change_link(args.command == "register-link")

    if args.command == "withdraw":
        return _start(withdraw)
    if args.command == "check-input":
        return _start(lambda s: check_input(args.seconds, args.replay, s.window_seconds))
    return _start(run)


def _start(command: Callable[[Settings], int]) -> int:
    load_dotenv(find_dotenv(usecwd=True))
    try:
        settings = load_settings(os.environ)
    except SettingsError as error:
        return _fail(str(error))
    setup_logging(settings.log_level)
    return command(settings)


if __name__ == "__main__":
    sys.exit(main())
