# the stop button lives in the dashboard, so we ask the server if it was pressed

import threading

from bond_agent.client import GatewayClient, SignInError, Unavailable
from bond_agent.log import log
from bond_agent.store import Store

CHECK_EVERY_S = 3.0


class RemoteSwitch:
    def __init__(self, store: Store, client: GatewayClient, user_id: str):
        self._store = store
        self._client = client
        self._user_id = user_id
        self._collecting = False
        self._closing = False
        self._wake = threading.Event()
        self._thread = threading.Thread(target=self._run, name="remote", daemon=True)
        # remembered, so a restart without internet doesn't start listening again
        self.stopped = store.get("stopped") == "1"

    def check(self) -> None:
        try:
            stopped = self._client.check_in(self._user_id, self._collecting)
        except Unavailable:
            return  # keep the last known answer
        if stopped != self.stopped:
            self._store.set("stopped", "1" if stopped else "0")
            self.stopped = stopped

    def start(self) -> None:
        self._thread.start()

    def report(self, collecting: bool) -> None:
        self._collecting = collecting
        self._wake.set()

    def close(self) -> None:
        self._closing = True
        self._wake.set()
        self._thread.join(timeout=2)

    def _run(self) -> None:
        while not self._closing:
            self._wake.wait(CHECK_EVERY_S)
            self._wake.clear()
            if self._closing:
                return
            try:
                self.check()
            except SignInError:
                log.error("the server refused the sign-in: start the agent again and sign in")
                return
