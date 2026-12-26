"""Every batch answered with 202 is still in the database after a crash and a restart (NFR-10).

It starts its own copy of docker-compose.yml (project bond-restart-test) with its own database
and removes it at the end, so your local data is not touched. Needs Docker and Python 3.11+.

Run: python tests/integration/restart_test.py
"""

import json
import os
import subprocess
import threading
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PORT = "18080"
API = f"http://127.0.0.1:{PORT}/api/v1"
ENV = os.environ | {
    "POSTGRES_USER": "test",
    "POSTGRES_PASSWORD": "test",
    "POSTGRES_DB": "test",
    "POSTGRES_PORT": "15432",
    "GATEWAY_PORT": PORT,
    "SEED_TEST_USERS": "true",
    "JWT_SECRET": "s" * 32,  # fixed, so the token is valid after the restart
    "JWT_ACCESS_TTL_MINUTES": "15",
}
WINDOWS = 3  # per batch
SENDERS = 4
KILL_AFTER = 200  # accepted batches


def compose(*args: str) -> str:
    cmd = ["docker", "compose", "-p", "bond-restart-test", *args]
    done = subprocess.run(
        cmd, cwd=ROOT, env=ENV, check=False, capture_output=True, text=True, encoding="utf-8"
    )
    if done.returncode:
        raise RuntimeError(f"{' '.join(cmd)}:\n{done.stderr}")
    return done.stdout


def post(path: str, body: dict, token: str = "") -> tuple[int, dict]:
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {token}"}
    request = urllib.request.Request(API + path, json.dumps(body).encode(), headers)
    try:
        with urllib.request.urlopen(request, timeout=15) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, json.load(e)


def make_batch(number: int) -> dict:
    """The typical example with its own ID and windows that no other batch has."""
    path = ROOT / "schemas/examples/batch/valid/01-typical-one-window.json"
    batch = json.loads(path.read_text(encoding="utf-8"))
    start = datetime(2026, 1, 1) + timedelta(minutes=5 * WINDOWS * number)
    batch["batch_id"] = str(uuid.uuid4())
    batch["day"]["date"] = f"{start:%Y-%m-%d}"
    batch["windows"] = [
        batch["windows"][0] | {"start": f"{start + timedelta(minutes=5 * i):%Y-%m-%dT%H:%M:%SZ}"}
        for i in range(WINDOWS)
    ]
    return batch


def stored() -> dict[str, int]:
    """batch_id -> number of its windows in the database."""
    sql = (
        "SELECT b.batch_id, count(w.batch_id) FROM telemetry.batches b"
        " LEFT JOIN telemetry.windows w USING (batch_id) GROUP BY 1"
    )
    out = compose(
        "exec", "-T", "postgres", "psql", "-U", "test", "-d", "test", "-AtF", " ", "-c", sql
    )
    return {batch_id: int(n) for batch_id, n in (line.split() for line in out.splitlines())}


def send_until_killed(token: str) -> tuple[set[str], list[dict]]:
    """Kills both containers during sending. Returns accepted IDs and batches without an answer."""
    accepted: set[str] = set()
    unanswered: list[dict] = []
    refused: list[tuple[int, dict]] = []
    stop = threading.Event()

    def sender(number: int) -> None:
        while not stop.is_set():
            batch = make_batch(number)
            try:
                status, answer = post("/batches", batch, token)
            except (
                OSError,
                ValueError,
            ):  # the connection broke: the client cannot know if it was saved
                unanswered.append(batch)
                return
            if status == 202:
                accepted.add(batch["batch_id"])
            elif status == 503:
                unanswered.append(batch)
                return
            else:
                refused.append((status, answer))
                return
            number += SENDERS

    threads = [threading.Thread(target=sender, args=(i,)) for i in range(SENDERS)]
    for t in threads:
        t.start()
    deadline = time.monotonic() + 60
    while (
        len(accepted) < KILL_AFTER
        and time.monotonic() < deadline
        and any(t.is_alive() for t in threads)
    ):
        time.sleep(0.01)
    try:
        compose("kill", "postgres", "backend")  # SIGKILL: no clean stop
    finally:
        stop.set()
        for t in threads:
            t.join()
    assert not refused, f"batches were refused: {refused}"
    assert len(accepted) >= KILL_AFTER, f"only {len(accepted)} batches were accepted"
    return accepted, unanswered


def check(accepted: set[str], when: str) -> None:
    rows = stored()
    lost = accepted - rows.keys()
    assert not lost, f"{when}: {len(lost)} of {len(accepted)} accepted batches are lost"
    partial = {i: n for i, n in rows.items() if n != WINDOWS}
    assert not partial, f"{when}: batches without all their windows: {partial}"
    print(f"ok: {when}: all {len(accepted)} accepted batches are in the database")


def main() -> None:
    compose("down", "-v")  # left from an interrupted run
    try:
        compose("up", "-d", "--build", "--wait", "backend")
        _, login = post("/auth/login", {"email": "employee@bond.test", "password": "bond-test"})
        token = login["access_token"]

        accepted, unanswered = send_until_killed(token)
        compose("up", "-d", "--wait", "backend")
        check(accepted, "after a crash")

        # The agent sends the batches without an answer again. Some of them can be stored already.
        for batch in unanswered:
            status, answer = post("/batches", batch, token)
            assert status == 202, f"sent again: {status} {answer}"
            accepted.add(batch["batch_id"])
        assert stored().keys() == accepted, (
            "the database has other batches than the ones that were sent"
        )
        print(
            f"ok: {len(unanswered)} batches without an answer were sent again and are stored once"
        )

        compose("down")  # removes the containers, keeps the volume
        compose("up", "-d", "--wait", "backend")
        check(accepted, "after down and up")
    finally:
        compose("down", "-v", "--rmi", "local")


if __name__ == "__main__":
    main()
