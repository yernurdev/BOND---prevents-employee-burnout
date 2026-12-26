"""Consent of the person at this computer (FR-31, FR-34). Nothing is collected without it."""

import time

from bond_agent.store import Store

# Raise the number when TEXT changes in meaning: everybody is asked again.
VERSION = 2

TEXT = """\
BOND looks for signs of overload in how you work, compared with your own usual rhythm.

Collected, as a summary of every 5 minutes:
  - typing rhythm: speed, time between keys, share of corrections
  - mouse: speed, number of movements and direction changes
  - how often you change the active window, but not which one
  - active time, work sessions and breaks

Never collected:
  - what you type, which keys you press, passwords
  - screenshots, window titles, web addresses, files

Who can see it:
  - the summaries: only you. On the server they have an ID instead of your name
  - your team lead and HR: only team totals, for groups of 5 or more people

An algorithm computes the level. It says nothing about your health, and no decision about
you is made from it automatically.

You can stop at any time: bond-agent consent --withdraw
This also deletes what is still on this computer. Summaries that were already sent stay on
the server.
"""


def is_given(store: Store) -> bool:
    return store.get("consent_version") == str(VERSION)


def give(store: Store) -> None:
    store.set("consent_at", time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    store.set("consent_version", str(VERSION))


def withdraw(store: Store) -> None:
    """Also deletes everything that is still on this computer and not sent."""
    store.clear()
