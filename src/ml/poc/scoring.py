"""Personal baseline, Z-scores and reasons. It needs no server, so it can move to the agent."""

import numpy as np

from .config import FEATURES, DetectorConfig
from .generator import Dataset

LABELS = {
    "keys_per_min": "typing speed",
    "dwell_ms": "key hold time",
    "flight_ms": "time between keys",
    "correction_rate": "corrections",
    "mouse_speed_px_s": "mouse speed",
    "mouse_direction_changes": "mouse direction changes",
    "window_switches": "window switches",
}


def zscore(value, mean, std):
    """FR-12: distance from the person's own mean, in the person's own standard deviations."""
    return (value - mean) / std


def daily_features(data: Dataset, cfg: DetectorConfig) -> np.ndarray:
    """Mean of each signal over the usable windows of a day, [user, day, signal].

    A window under 30 active seconds is not used (FR-10). A day with too few usable
    windows is NaN: "no data", never "tired".
    """
    usable = data.active_seconds >= cfg.min_active_seconds
    count = usable.sum(axis=2)
    enough = count >= cfg.min_valid_windows
    columns = []
    for name in FEATURES:
        total = np.where(usable, data.windows[name], 0.0).sum(axis=2)
        columns.append(np.where(enough, total / np.maximum(count, 1), np.nan))
    return np.stack(columns, axis=-1)


def personal_z(daily: np.ndarray, cfg: DetectorConfig) -> np.ndarray:
    """Z-score of each day against the person's earlier usable days only (FR-11, FR-12)."""
    result = np.full(daily.shape, np.nan)
    for user in range(daily.shape[0]):
        for day in range(cfg.baseline_min_days, daily.shape[1]):
            past = daily[user, :day]
            past = past[~np.isnan(past[:, 0])][-cfg.baseline_max_days :]
            if len(past) < cfg.baseline_min_days or np.isnan(daily[user, day, 0]):
                continue
            std = np.maximum(past.std(axis=0, ddof=1), 1e-9)
            result[user, day] = zscore(daily[user, day], past.mean(axis=0), std)
    return result


def fatigue_score(z: np.ndarray, cfg: DetectorConfig) -> np.ndarray:
    """Mean Z-score in the direction of tiredness. A day without data gets 0."""
    signs = np.array(list(FEATURES.values()))
    return np.nan_to_num(np.clip(z * signs, -cfg.z_clip, cfg.z_clip).mean(axis=-1), nan=0.0)


def hours_rules(data: Dataset, cfg: DetectorConfig) -> np.ndarray:
    """How many of the four rules about hours and breaks are met on each day."""
    hours = data.active_hours
    week = np.stack(
        [hours[:, max(0, d - 4) : d + 1].sum(axis=1) for d in range(hours.shape[1])], axis=1
    )
    return (
        (hours > cfg.long_day_hours).astype(int)
        + (data.long_stretches >= cfg.long_stretches)
        + (data.late_minutes > cfg.late_minutes)
        + (week > cfg.week_hours)
    )


def reasons(z_day: np.ndarray, limit: int = 3) -> list[str]:
    """FR-30: one to three signals that moved most towards tiredness, in plain words."""
    names, signs = list(FEATURES), np.array(list(FEATURES.values()))
    if np.isnan(z_day).any():
        return []
    towards = z_day * signs
    order = [i for i in np.argsort(-towards, kind="stable") if towards[i] > 0][:limit]
    return [
        f"{LABELS[names[i]]} {'higher' if z_day[i] > 0 else 'lower'} than your usual level"
        for i in order
    ]
