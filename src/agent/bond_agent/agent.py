"""The running agent: consent, capture, windows, queue, sending."""

import threading
import time
from collections.abc import Callable
from typing import Protocol

from bond_agent import __version__, consent
from bond_agent.aggregator import WindowAggregator
from bond_agent.batch import WINDOW_SECONDS, save_window
from bond_agent.capture import InputCapture
from bond_agent.client import GatewayClient, Unavailable
from bond_agent.events import Emit
from bond_agent.features import WindowFeatures
from bond_agent.log import log
from bond_agent.sender import Sender
from bond_agent.store import Store
from bond_agent.switches import ActiveWindow, SwitchCounter, find_active_window


class AgentError(Exception):
    """The agent cannot start. The text is shown to the user."""


class Capture(Protocol):
    def start(self) -> None: ...
    def stop(self) -> None: ...


def find_account(store: Store, client: GatewayClient) -> str:
    """Sign in and return the pseudonymous ID. Without a connection the last known ID is used."""
    known = store.get("user_id")
    try:
        user_id = client.sign_in()
    except Unavailable:
        if known is None:
            raise AgentError("the first start needs a connection to the server") from None
        log.warning("no connection to the server: batches wait on this computer")
        return known
    if known not in (None, user_id):
        # Another person: the consent of the first one does not count for them.
        consent.withdraw(store)
        store.set("user_id", user_id)
        raise AgentError("this is another account, it needs its own consent: bond-agent consent")
    store.set("user_id", user_id)
    return user_id


def run(
    store: Store,
    client: GatewayClient,
    stop: threading.Event,
    make_capture: Callable[[Emit], Capture] = InputCapture,
    active_window: ActiveWindow | None = None,
) -> None:
    """Collect and send until stop is set or the consent is withdrawn."""
    if not consent.is_given(store):
        raise AgentError("nothing is collected without your consent: bond-agent consent")
    user_id = find_account(store, client)
    sender = Sender(store, client, user_id)

    def on_window(window: WindowFeatures) -> None:
        # Checked here too: the consent can be withdrawn while the window is open.
        if consent.is_given(store) and save_window(store, user_id, window, time.time()):
            sender.wake()

    active_window = active_window or find_active_window()
    aggregator = WindowAggregator(
        WINDOW_SECONDS, on_window, count_switches=active_window is not None
    )
    switches = SwitchCounter(aggregator.add, active_window) if active_window else None
    capture = make_capture(aggregator.add)
    sender.start()
    capture.start()
    log.info("agent %s started, collecting", __version__)
    try:
        while not stop.wait(timeout=1):
            if not consent.is_given(store):
                log.info("consent is withdrawn")
                break
            if switches:
                switches.poll()
            aggregator.tick(time.time())
    finally:
        capture.stop()
        aggregator.flush()
        sender.stop()
    log.info("agent stopped, %d batches wait to be sent", store.count_batches())
