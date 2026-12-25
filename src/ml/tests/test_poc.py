import json
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from jsonschema import Draft202012Validator

from poc.config import FEATURES, DetectorConfig, GeneratorConfig
from poc.evaluate import metrics, pick_threshold, run_once, split_users
from poc.generator import Dataset, generate, to_batch
from poc.scoring import daily_features, fatigue_score, hours_rules, personal_z, reasons, zscore

DET = DetectorConfig()
SMALL = GeneratorConfig(n_users=20, n_days=12)
SCHEMA = Path(__file__).parents[3] / "schemas" / "batch.v1.schema.json"
BANNED = ("burnout", "diagnos", "depress", "disease")


@pytest.fixture(scope="module")
def data() -> Dataset:
    return generate(SMALL, seed=1)


def test_zscore_example_from_fr12():
    assert zscore(240, 200, 20) == 2.0


def test_no_score_before_five_days_fr11(data):
    z = personal_z(daily_features(data, DET), DET)
    assert np.isnan(z[:, :5]).all()
    assert not np.isnan(z[:, 5:]).all()


def test_baseline_uses_only_earlier_days(data):
    daily = daily_features(data, DET)
    changed = daily.copy()
    changed[:, 9:] *= 5
    before, after = personal_z(daily, DET), personal_z(changed, DET)
    np.testing.assert_array_equal(before[:, :9], after[:, :9])


def test_baseline_is_personal(data):
    daily = daily_features(data, DET)
    changed = daily.copy()
    changed[1:] *= 3
    np.testing.assert_array_equal(personal_z(daily, DET)[0], personal_z(changed, DET)[0])


def test_baseline_forgets_days_older_than_four_weeks():
    daily = np.random.default_rng(0).normal(100, 5, (1, 30, len(FEATURES)))
    changed = daily.copy()
    changed[0, 0] = 10_000
    np.testing.assert_array_equal(personal_z(daily, DET)[0, 29], personal_z(changed, DET)[0, 29])


def test_short_window_is_ignored_fr10(data):
    short = data.active_seconds < 30
    noisy = {k: np.where(short, 9999.0, v) for k, v in data.windows.items()}
    a, b = daily_features(data, DET), daily_features(replace(data, windows=noisy), DET)
    np.testing.assert_array_equal(a, b)


def test_day_without_input_is_no_data_not_tired(data):
    seconds = data.active_seconds.copy()
    seconds[0, 8] = 10
    z = personal_z(daily_features(replace(data, active_seconds=seconds), DET), DET)
    assert np.isnan(z[0, 8]).all()
    assert fatigue_score(z, DET)[0, 8] == 0
    assert reasons(z[0, 8]) == []


def test_score_grows_in_the_direction_of_tiredness():
    signs = np.array(list(FEATURES.values()), dtype=float)
    assert fatigue_score(signs, DET) == 1.0
    assert fatigue_score(-signs, DET) == -1.0


def test_one_extreme_signal_is_clipped():
    z = np.zeros(len(FEATURES))
    z[2] = 1000
    assert fatigue_score(z, DET) == pytest.approx(DET.z_clip / len(FEATURES))


def test_same_input_gives_same_result_nfr17():
    assert run_once(SMALL, seed=3) == run_once(SMALL, seed=3)


def test_one_to_three_reasons_without_medical_words_fr30_nfr18():
    z = np.array([-2.0, 0.1, 1.5, 3.0, 0.0, 0.5, -1.0])
    found = reasons(z)
    assert found == [
        "corrections higher than your usual level",
        "typing speed lower than your usual level",
        "time between keys higher than your usual level",
    ]
    assert not any(word in text for text in found for word in BANNED)


def test_hours_rules_count():
    one = np.ones((1, 5))
    day = Dataset({}, one, one * 9.5, one * 2, one * 61, one > 0)
    counts = hours_rules(day, DET)[0]
    assert counts[0] == 3  # long day, few breaks, late work
    assert counts[4] == 4  # 47.5 hours in five days


def test_users_are_in_one_group_only():
    train, val, test = split_users(200, seed=1)
    assert (len(train), len(val), len(test)) == (120, 40, 40)
    assert len(set(train) | set(val) | set(test)) == 200


def test_metrics_by_hand():
    flag = np.array([True, True, False, False, False])
    tired = np.array([True, False, True, False, False])
    assert metrics(flag, tired) == {
        "precision": 0.5,
        "recall": 0.5,
        "f1": 0.5,
        "false_alerts_per_week": 1.0,
    }


def test_threshold_keeps_the_false_alert_limit():
    rng = np.random.default_rng(0)
    score, tired = rng.random(5000), rng.random(5000) < 0.1
    limit = pick_threshold(score, tired)
    assert metrics(score >= limit, tired)["false_alerts_per_week"] <= 1.0


def test_generated_day_matches_the_batch_schema_nfr03(data):
    validator = Draft202012Validator(json.loads(SCHEMA.read_text()))
    batch = to_batch(data, user=0, day=0)
    validator.validate(batch)
    assert "tired" not in json.dumps(batch)
