"""Generated 5-minute windows for many people. No real person's data is used."""

from dataclasses import dataclass

import numpy as np

from .config import FEATURES, LEVELS, GeneratorConfig


@dataclass(frozen=True)
class Dataset:
    windows: dict[str, np.ndarray]  # signal -> [user, day, window]
    active_seconds: np.ndarray  # [user, day, window]
    active_hours: np.ndarray  # [user, day]
    long_stretches: np.ndarray  # [user, day], two hours without a 5-minute break
    late_minutes: np.ndarray  # [user, day]
    tired: np.ndarray  # [user, day], known only to the evaluation


def generate(cfg: GeneratorConfig, seed: int) -> Dataset:
    rng = np.random.default_rng(seed)
    days = (cfg.n_users, cfg.n_days)
    cells = (*days, cfg.n_windows)

    tired = rng.random(days) < cfg.tired_share
    reading = rng.random(days) < cfg.reading_share
    focus = rng.random(days) < cfg.focus_share
    language = rng.random(days) < cfg.language_share

    # Tired days are somewhat longer, so rules about hours also have a real chance.
    usual_hours = rng.normal(8.0, 0.5, (cfg.n_users, 1))
    active_hours = usual_hours + rng.normal(0, 0.7, days) + 0.6 * tired + 0.6 * focus
    long_stretches = rng.poisson(0.5 + 0.6 * tired + 0.5 * focus)
    late_minutes = rng.exponential(15.0 + 20.0 * tired)

    windows = {}
    for name, sign in FEATURES.items():
        level, between, daily, within = LEVELS[name]
        day_level = rng.normal(level, between, (cfg.n_users, 1)) + rng.normal(0, daily, days)
        day_level = day_level + sign * cfg.shift * daily * tired
        if name in ("keys_per_min", "flight_ms", "correction_rate", "window_switches"):
            day_level = day_level - sign * 1.0 * daily * focus
        if name in ("flight_ms", "correction_rate"):
            day_level = day_level + 1.0 * daily * language
        values = day_level[..., None] + rng.normal(0, within, cells)
        windows[name] = np.maximum(values, 0.0)
    windows["correction_rate"] = np.minimum(windows["correction_rate"], 1.0)

    usable = rng.random(cells) < np.where(reading, 0.08, 0.75)[..., None]
    active_seconds = np.where(usable, rng.integers(60, 301, cells), rng.integers(0, 30, cells))
    return Dataset(windows, active_seconds, active_hours, long_stretches, late_minutes, tired)
