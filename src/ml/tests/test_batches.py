import json
from datetime import date

import pytest
from jsonschema import Draft202012Validator

from poc.batches import SCHEMA, main, make_batches

USERS, DAYS = 10, 15


@pytest.fixture(scope="module")
def batches() -> list[dict]:
    return list(make_batches(USERS, DAYS, seed=1))


def test_every_batch_passes_the_schema_nfr03(batches):
    validator = Draft202012Validator(json.loads(SCHEMA.read_text(encoding="utf-8")))
    assert len(batches) == USERS * DAYS
    for batch in batches:
        validator.validate(batch)


def test_batches_do_not_say_who_is_tired(batches):
    assert "tired" not in json.dumps(batches)


def test_ids_are_unique_also_with_another_seed(batches):
    other = list(make_batches(USERS, DAYS, seed=2))
    assert len({b["batch_id"] for b in batches + other}) == 2 * USERS * DAYS
    assert len({b["pseudo_user_id"] for b in batches + other}) == 2 * USERS


def test_same_seed_gives_the_same_batches(batches):
    assert list(make_batches(USERS, DAYS, seed=1)) == batches


def test_only_working_days():
    # 2026-01-10 is a Saturday
    days = [b["day"]["date"] for b in make_batches(1, 6, seed=1, first_day=date(2026, 1, 10))]
    assert days == [f"2026-01-{d}" for d in (12, 13, 14, 15, 16, 19)]


def test_day_numbers_match_the_windows(batches):
    for batch in batches:
        day, rows = batch["day"], batch["windows"]
        starts = [row["start"] for row in rows]
        assert starts == sorted(set(starts))
        assert {start[:10] for start in starts} == {day["date"]}
        assert sum(day["session_lengths_min"]) == 5 * len(rows)
        assert len(day["session_lengths_min"]) == len(day["break_lengths_min"]) + 1
        late = sum(row["active_seconds"] for row in rows if row["outside_working_hours"])
        assert late == 60 * day["after_hours_min"]


def test_every_day_has_a_lunch_break(batches):
    assert all(max(b["day"]["break_lengths_min"]) >= 30 for b in batches)


def test_command_writes_one_file_per_day(tmp_path, capsys):
    main(["--users", "2", "--days", "3", "--out", str(tmp_path)])
    files = sorted(tmp_path.glob("*/*.json"))
    assert len(files) == 6
    first = json.loads(files[0].read_text(encoding="utf-8"))
    assert files[0].parent.name == first["pseudo_user_id"]
    assert files[0].stem == first["day"]["date"]
    assert "6 batches of 2 people" in capsys.readouterr().out


@pytest.mark.parametrize("wrong", (["--users", "0"], ["--days", "-1"], ["--seed", "-1"]))
def test_wrong_numbers_are_refused(wrong, tmp_path):
    with pytest.raises(SystemExit):
        main([*wrong, "--out", str(tmp_path)])
    assert not list(tmp_path.iterdir())
