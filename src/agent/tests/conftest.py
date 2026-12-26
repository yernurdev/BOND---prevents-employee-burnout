import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from bond_agent.features import MeanVar, WindowFeatures
from bond_agent.store import Store

SCHEMA = Path(__file__).resolve().parents[3] / "schemas/batch.v1.schema.json"


@pytest.fixture
def store(tmp_path):
    store = Store(tmp_path / "bond" / "agent.db")
    yield store
    store.close()


@pytest.fixture(scope="session")
def schema():
    return Draft202012Validator(json.loads(SCHEMA.read_text(encoding="utf-8")))


@pytest.fixture
def make_window():
    def make(start: float) -> WindowFeatures:
        return WindowFeatures(
            start=start,
            active_seconds=240,
            insufficient=False,
            keys_per_min=58.2,
            dwell_ms=MeanVar(96.1, 210.4),
            flight_ms=None,
            correction_rate=0.083,
            mouse_events_per_min=140.5,
            mouse_speed_px_s=412.0,
            mouse_direction_changes=37,
            window_switches=6,
        )

    return make
