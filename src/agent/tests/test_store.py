import sys

import pytest

from bond_agent.store import KEEP_SECONDS, Store

USER = "u_8f3a2b1c9d0e"
OTHER = "u_4d7e1f60a2b8"


def batch(batch_id: str, user_id: str = USER) -> dict:
    return {"batch_id": batch_id, "pseudo_user_id": user_id}


def test_batches_come_out_in_order_and_survive_a_restart(tmp_path):
    path = tmp_path / "agent.db"
    store = Store(path)
    store.add_batch(batch("a"), [300], now=1)
    store.add_batch(batch("b"), [600], now=1)
    store.close()

    store = Store(path)
    assert store.next_batch(USER) == batch("a")
    store.remove_batch("a")
    assert store.next_batch(USER) == batch("b")
    store.remove_batch("b")
    assert store.next_batch(USER) is None
    assert store.active_windows(USER, 0, 900) == [300, 600]
    store.close()


def test_accounts_do_not_mix(store):
    store.add_batch(batch("a", OTHER), [300], now=1)
    assert store.next_batch(USER) is None
    assert store.active_windows(USER, 0, 900) == []


def test_data_older_than_7_days_is_deleted(store):
    store.add_batch(batch("old"), [0], now=0)
    store.add_batch(batch("new"), [600], now=600)
    assert store.remove_old(now=KEEP_SECONDS + 300) == 1
    assert store.next_batch(USER) == batch("new")
    assert store.active_windows(USER, 0, 900) == [600]


def test_a_batch_that_cannot_be_saved_leaves_nothing(store):
    store.add_batch(batch("a"), [300], now=1)
    with pytest.raises(Exception, match="UNIQUE"):
        store.add_batch(batch("a"), [600], now=1)
    assert store.active_windows(USER, 0, 900) == [300]


@pytest.mark.skipif(sys.platform == "win32", reason="Windows has no POSIX file modes")
def test_only_the_owner_can_read_the_file(tmp_path):
    path = tmp_path / "bond" / "agent.db"
    Store(path).close()
    assert path.stat().st_mode & 0o077 == 0
    assert path.parent.stat().st_mode & 0o077 == 0
