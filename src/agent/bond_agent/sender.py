import random
import threading
import time
from collections.abc import Callable

from bond_agent.client import Answer, GatewayClient, SignInError, Unavailable
from bond_agent.log import log
from bond_agent.store import Store

FIRST_DELAY_S = 5.0
MAX_DELAY_S = 300.0


class Sender:
    def __init__(
        self,
        store: Store,
        client: GatewayClient,
        user_id: str,
        clock: Callable[[], float] = time.time,
    ):
        self._store = store
        self._client = client
        self._user_id = user_id
        self._clock = clock
        self._wake = threading.Event()
        self._stopping = False
        self._thread = threading.Thread(target=self._run, name="sender", daemon=True)

    def start(self) -> None:
        self._thread.start()

    def wake(self) -> None:
        self._wake.set()

    def stop(self, timeout: float = 15) -> None:
        self._stopping = True
        self._wake.set()
        self._thread.join(timeout)

    def send_all(self) -> bool:
        expired = self._store.remove_old(self._clock())
        if expired:
            log.warning("%d batches were not sent for 7 days and are deleted", expired)
        try:
            while batch := self._store.next_batch(self._user_id):
                answer = self._client.send(batch)
                if answer is Answer.STOPPED:
                    return True  # the agent deletes the rest itself
                if answer is Answer.REFUSED:
                    log.error("batch %s is not valid and is deleted", batch["batch_id"])
                # only after the answer. If we crash before this, the server skips the duplicate
                self._store.remove_batch(batch["batch_id"])
        except Unavailable as error:
            log.warning("cannot send now, will try again: %s", error)
            return False
        except SignInError:
            log.error("the server refused the sign-in: start the agent again and sign in")
            return False
        return True

    def _run(self) -> None:
        delay = FIRST_DELAY_S
        while True:
            self._wake.clear()
            stopping = self._stopping
            if self.send_all():
                delay, pause = FIRST_DELAY_S, None
            else:
                # jitter, so agents don't all come back at once
                pause = delay * random.uniform(0.5, 1)
                delay = min(delay * 2, MAX_DELAY_S)
            if stopping:
                return
            self._wake.wait(pause)
