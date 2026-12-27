# the text itself is in the dashboard: src/dashboard/src/connect/ConsentText.tsx

import time

from bond_agent.store import Store

# same number as in ConsentText.tsx. Bump both when the text changes, everyone gets asked again
VERSION = 4


def is_given(store: Store) -> bool:
    return store.get("consent_version") == str(VERSION)


def give(store: Store) -> None:
    store.set("consent_at", time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    store.set("consent_version", str(VERSION))


def suspend(store: Store) -> None:
    """A running agent sees this and stops. Unlike withdraw, nothing is deleted."""
    store.set("consent_version", "")


def withdraw(store: Store) -> None:
    store.clear()
