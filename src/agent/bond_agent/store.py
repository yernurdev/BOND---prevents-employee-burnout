# raw events never get here, only ready features

import json
import sqlite3
import threading
from datetime import datetime
from pathlib import Path
from typing import Any

KEEP_SECONDS = 7 * 24 * 3600

_TABLES = """
CREATE TABLE IF NOT EXISTS settings (
    name  TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS batches (
    batch_id   TEXT PRIMARY KEY,
    user_id    TEXT NOT NULL,
    created_at REAL NOT NULL,
    body       TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS active_windows (
    user_id TEXT NOT NULL,
    start   INTEGER NOT NULL,
    PRIMARY KEY (user_id, start)
);
"""


class Store:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        path.touch(mode=0o600)  # only you can read it
        self._lock = threading.Lock()
        self._db = sqlite3.connect(path, check_same_thread=False)
        # really wipe deleted rows
        self._db.execute("PRAGMA secure_delete = ON")
        self._db.executescript(_TABLES)

    def close(self) -> None:
        with self._lock:
            self._db.close()

    def get(self, name: str) -> str | None:
        with self._lock:
            row = self._db.execute("SELECT value FROM settings WHERE name = ?", (name,)).fetchone()
        return row[0] if row else None

    def set(self, name: str, value: str) -> None:
        with self._lock, self._db:
            self._db.execute("INSERT OR REPLACE INTO settings VALUES (?, ?)", (name, value))

    def clear(self) -> None:
        with self._lock, self._db:
            for table in ("settings", "batches", "active_windows"):
                self._db.execute(f"DELETE FROM {table}")

    def active_windows(self, user_id: str, since: float, until: float) -> list[int]:
        with self._lock:
            rows = self._db.execute(
                "SELECT start FROM active_windows WHERE user_id = ? AND start >= ? AND start < ?"
                " ORDER BY start",
                (user_id, since, until),
            ).fetchall()
        return [start for (start,) in rows]

    def add_batch(self, batch: dict[str, Any], starts: list[int], now: float) -> None:
        user_id = batch["pseudo_user_id"]
        with self._lock, self._db:
            self._db.executemany(
                "INSERT OR IGNORE INTO active_windows VALUES (?, ?)",
                [(user_id, start) for start in starts],
            )
            self._db.execute(
                "INSERT INTO batches VALUES (?, ?, ?, ?)",
                (batch["batch_id"], user_id, now, json.dumps(batch)),
            )

    def next_batch(self, user_id: str) -> dict[str, Any] | None:
        with self._lock:
            row = self._db.execute(
                "SELECT body FROM batches WHERE user_id = ? ORDER BY created_at, rowid LIMIT 1",
                (user_id,),
            ).fetchone()
        return json.loads(row[0]) if row else None

    def remove_batch(self, batch_id: str) -> None:
        with self._lock, self._db:
            self._db.execute("DELETE FROM batches WHERE batch_id = ?", (batch_id,))

    def drop_unsent(self, user_id: str) -> None:
        # their windows too, or they would still count as work time of the day
        with self._lock, self._db:
            rows = self._db.execute("SELECT body FROM batches WHERE user_id = ?", (user_id,))
            starts = [
                (user_id, int(datetime.fromisoformat(window["start"]).timestamp()))
                for (body,) in rows.fetchall()
                for window in json.loads(body)["windows"]
            ]
            self._db.executemany(
                "DELETE FROM active_windows WHERE user_id = ? AND start = ?", starts
            )
            self._db.execute("DELETE FROM batches WHERE user_id = ?", (user_id,))

    def count_batches(self) -> int:
        with self._lock:
            return self._db.execute("SELECT count(*) FROM batches").fetchone()[0]

    def remove_old(self, now: float) -> int:
        limit = now - KEEP_SECONDS
        with self._lock, self._db:
            self._db.execute("DELETE FROM active_windows WHERE start < ?", (limit,))
            return self._db.execute("DELETE FROM batches WHERE created_at < ?", (limit,)).rowcount
