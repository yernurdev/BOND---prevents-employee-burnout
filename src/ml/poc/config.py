"""All settings of the experiment. They were fixed before the first full run (docs/adr/ADR-003)."""

from dataclasses import dataclass

# Daily signals. The sign says in which direction a tired day is assumed to move the signal.
FEATURES: dict[str, int] = {
    "keys_per_min": -1,
    "dwell_ms": +1,
    "flight_ms": +1,
    "correction_rate": +1,
    "mouse_speed_px_s": -1,
    "mouse_direction_changes": +1,
    "window_switches": +1,
}

# Person level (mean, spread between people), daily variation, variation between windows.
LEVELS: dict[str, tuple[float, float, float, float]] = {
    "keys_per_min": (60.0, 12.0, 6.0, 15.0),
    "dwell_ms": (95.0, 12.0, 4.0, 10.0),
    "flight_ms": (200.0, 30.0, 10.0, 30.0),
    "correction_rate": (0.08, 0.02, 0.008, 0.03),
    "mouse_speed_px_s": (420.0, 70.0, 30.0, 90.0),
    "mouse_direction_changes": (35.0, 8.0, 4.0, 12.0),
    "window_switches": (6.0, 1.5, 0.8, 2.5),
}


@dataclass(frozen=True)
class GeneratorConfig:
    n_users: int = 200
    n_days: int = 40  # working days, eight weeks
    n_windows: int = 96  # 5-minute windows in eight hours
    tired_share: float = 0.10
    shift: float = 1.0  # change of each signal on a tired day, in daily SDs
    # Things that can confuse the detector (share of days, independent of tiredness).
    reading_share: float = 0.08  # reading and meetings: very little input
    focus_share: float = 0.10  # deep focus: long day, fast and steady typing
    language_share: float = 0.08  # another keyboard language: slower, more corrections


@dataclass(frozen=True)
class DetectorConfig:
    min_active_seconds: int = 30  # FR-10
    min_valid_windows: int = 12  # one hour of usable input, otherwise the day is "no data"
    baseline_min_days: int = 5  # FR-11
    baseline_max_days: int = 20  # FR-11: last four weeks
    z_clip: float = 3.0
    # Rules about hours, docs/Verification_Plan.md section 5
    long_day_hours: float = 9.0
    long_stretches: int = 2
    late_minutes: float = 60.0
    week_hours: float = 45.0


SHIFTS = (0.0, 0.5, 1.0, 1.5)
SEEDS = (1, 2, 3, 4, 5)
MAX_FALSE_ALERTS_PER_WEEK = 1.0
