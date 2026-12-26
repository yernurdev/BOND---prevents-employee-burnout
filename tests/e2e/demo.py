"""Sends fake work days through the real agent code and checks the backend. Run: make demo"""

import argparse
import random
import sys
import tempfile
import time
from collections.abc import Iterator
from concurrent.futures import ProcessPoolExecutor
from datetime import date, datetime, timedelta
from pathlib import Path

import httpx
from bond_agent.aggregator import WindowAggregator
from bond_agent.batch import WINDOW_SECONDS, save_window
from bond_agent.client import GatewayClient
from bond_agent.events import InputEvent, KeyClass, KeyStroke, MouseAction, MouseEvent, WindowSwitch
from bond_agent.sender import Sender
from bond_agent.store import Store

EMAIL, PASSWORD = "employee@bond.test", "bond-test"

# work, break, work... in minutes
PLAN = (50, 10, 95, 45, 60, 15, 40)


def session_times(plan: list[int], start: float, end: float) -> list[tuple[float, float]]:
    times, at = [], start
    for i, minutes in enumerate(plan):
        until = min(at + minutes * 60, end)
        if i % 2 == 0 and until > at:
            times.append((at, until))
        at = until
    return times


def work(rng: random.Random, start: float, end: float, slow: float) -> Iterator[InputEvent]:
    at = start
    while at < end - 30:
        for _ in range(rng.randint(10, 60)):
            hold = rng.gauss(0.095, 0.015)
            key = KeyClass.CORRECTION if rng.random() < 0.08 * slow**2 else KeyClass.OTHER
            yield KeyStroke(at, at + max(hold, 0.03), key)
            at += max(hold, 0.03) + max(rng.gauss(0.2 * slow, 0.06), 0.02)
        x, y = rng.uniform(0, 1500), rng.uniform(0, 900)
        for _ in range(rng.randint(20, 80)):
            x, y = x + rng.gauss(6, 12), y + rng.gauss(2, 12)
            yield MouseEvent(at, MouseAction.MOVE, x, y)
            at += 0.03
        yield MouseEvent(at, MouseAction.CLICK, x, y)
        at += rng.uniform(1, 25)
        if rng.random() < 0.7 * slow:
            yield WindowSwitch(at)


def midnight(day: date) -> float:
    return datetime.combine(day, datetime.min.time()).timestamp()


def day_times(plan: list[int], day: date, now: float) -> tuple[float, float]:
    # today ends now, so nothing is in the future
    if day < date.fromtimestamp(now):
        start = midnight(day) + 9 * 3600
        return start, start + sum(plan) * 60
    end = now - now % WINDOW_SECONDS
    return max(midnight(day), end - sum(plan) * 60), end


def send_days(email: str, url: str, earlier_days: int) -> str:
    """One person: events, windows, queue, backend. Returns what happened."""
    client = GatewayClient(url)
    client.use_password(email, PASSWORD)
    user_id = client.sign_in()
    now = time.time()
    today = date.fromtimestamp(now)
    days = [today - timedelta(days=n) for n in range(earlier_days, -1, -1)]
    days = [day for day in days if day.weekday() < 5 or day == today]
    # a second run would mix two versions of the same day
    summaries = Summaries(url, email)
    days = [day for day in days if not summaries.get(day)["enough_data"]]
    if not days:
        return f"{email}: the test days are already there"
    expected: dict[date, list[int]] = {}

    with tempfile.TemporaryDirectory() as folder:
        store = Store(Path(folder) / "agent.db")
        aggregator = WindowAggregator(
            WINDOW_SECONDS, lambda window: save_window(store, user_id, window, now)
        )
        for day in days:
            rng = random.Random(f"{email} {day}")
            plan = [max(5, m + 5 * rng.randint(-2, 2)) for m in PLAN]
            sessions = session_times(plan, *day_times(plan, day, now))
            # every day is a bit different, today is slower so there is something to see
            slow = 1.2 if day == today else rng.gauss(1, 0.04)
            for start, end in sessions:
                for event in work(rng, start, end, slow):
                    aggregator.add(event)
            aggregator.flush()
            expected[day] = [round((end - start) / 60) for start, end in sessions]
        batches = store.count_batches()
        sent = Sender(store, client, user_id).send_all()
        store.close()
    if not sent:
        raise DemoError(f"{email}: the backend did not take all batches")

    for day, sessions in expected.items():
        summary = summaries.get(day)
        if sessions and summary["updated_at"] is None:
            raise DemoError(f"{email} {day}: the backend has no data")
        if day < today and summary["session_lengths_min"] != sessions:
            got = summary["session_lengths_min"]
            raise DemoError(f"{email} {day}: sessions {got}, expected {sessions}")
    return f"{email}: {batches} batches for {len(days)} days, the numbers match"


class DemoError(Exception):
    pass


class Summaries:
    def __init__(self, url: str, email: str):
        self._http = httpx.Client(base_url=url, timeout=10)
        answer = self._http.post("/auth/login", json={"email": email, "password": PASSWORD})
        token = answer.raise_for_status().json()["access_token"]
        self._http.headers["Authorization"] = f"Bearer {token}"

    def get(self, day: date) -> dict:
        answer = self._http.get("/me/summary", params={"date": day.isoformat()})
        return answer.raise_for_status().json()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--url", default="http://localhost:8080/api/v1")
    parser.add_argument("--dashboard", default="http://localhost:5173")
    parser.add_argument("--earlier-days", type=int, default=28)
    args = parser.parse_args()

    # the team needs less history than the main account
    people = [(EMAIL, args.earlier_days)]
    people += [(f"employee{n}@bond.test", min(args.earlier_days, 13)) for n in range(2, 7)]
    with ProcessPoolExecutor(max_workers=3) as pool:
        jobs = [pool.submit(send_days, email, args.url, days) for email, days in people]
        try:
            for job in jobs:
                print(job.result())
        except DemoError as error:
            return fail(str(error))
    print(f"\nOpen {args.dashboard}, the password is {PASSWORD}")
    print(f"  {EMAIL}: own days\n  manager@bond.test: the team")
    return 0


def fail(text: str) -> int:
    print(f"demo failed: {text}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
