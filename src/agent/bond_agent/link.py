# connects this computer to an account: the user agrees in the browser, no password here

import sys
import threading
import time
import webbrowser
from collections.abc import Callable
from urllib.parse import urlsplit

from bond_agent import consent
from bond_agent.client import GatewayClient, LinkExpiredError, Unavailable
from bond_agent.store import Store

ASK_EVERY_S = 2.0

OpenPage = Callable[[str], object]


class NotConnected(Exception):
    pass


def is_linked(store: Store) -> bool:
    return store.get("device_token") is not None and consent.is_given(store)


def connect(
    store: Store,
    client: GatewayClient,
    stop: threading.Event,
    say: Callable[[str], None],
    open_page: OpenPage = webbrowser.open,
    take_over: Callable[[], None] = lambda: None,
) -> None:
    """Waits for the button Agree. Nothing is collected before it (FR-31).

    take_over stops an agent that still runs for the previous account. It is called only after
    Agree, so with "Not now" everything stays as it was.
    """
    try:
        link = client.new_link("windows" if sys.platform == "win32" else "macos", consent.VERSION)
    except Unavailable:
        raise NotConnected("the BOND server does not answer, try again later") from None
    if urlsplit(link.url).scheme not in ("http", "https"):
        raise NotConnected("the server sent a wrong address")
    say(f"Continue in the browser. If it did not open, go to {link.url}")
    open_page(link.url)

    end = time.monotonic() + link.expires_in
    while time.monotonic() < end and not stop.wait(ASK_EVERY_S):
        try:
            token = client.pick_up_token(link.secret)
        except Unavailable:
            continue
        except LinkExpiredError:
            break
        if token:
            _remember(store, client, token, take_over)
            return
    raise NotConnected("nobody agreed in the browser, nothing is collected")


def _remember(
    store: Store, client: GatewayClient, token: str, take_over: Callable[[], None]
) -> None:
    client.use_device(token)
    try:
        user_id = client.sign_in()
    except Unavailable:
        raise NotConnected("the connection was lost, try again") from None
    take_over()
    if store.get("user_id") != user_id:
        store.clear()  # nothing of the previous person stays
    store.set("user_id", user_id)
    store.set("device_token", token)
    consent.give(store)
