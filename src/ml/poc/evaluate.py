"""Compare three detectors on generated data. Run: python -m poc.evaluate"""

import argparse
import json
from dataclasses import replace
from pathlib import Path

import numpy as np
from sklearn.ensemble import IsolationForest

from .config import MAX_FALSE_ALERTS_PER_WEEK, SEEDS, SHIFTS, DetectorConfig, GeneratorConfig
from .generator import generate
from .scoring import daily_features, fatigue_score, hours_rules, personal_z


def split_users(n_users: int, seed: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """60/20/20 by person, so nobody is in two groups."""
    order = np.random.default_rng(10_000 + seed).permutation(n_users)
    a, b = int(0.6 * n_users), int(0.8 * n_users)
    return order[:a], order[a:b], order[b:]


def metrics(flag: np.ndarray, tired: np.ndarray) -> dict[str, float]:
    tp, fp, fn = (flag & tired).sum(), (flag & ~tired).sum(), (~flag & tired).sum()
    return {
        "precision": float(tp / max(tp + fp, 1)),
        "recall": float(tp / max(tp + fn, 1)),
        "f1": float(2 * tp / max(2 * tp + fp + fn, 1)),
        "false_alerts_per_week": float(fp / (flag.size / 5)),
    }


def pick_threshold(score: np.ndarray, tired: np.ndarray) -> float:
    """Best F1 on the validation group with at most one false alert per person per week."""
    best, best_f1 = float("inf"), -1.0
    for limit in np.unique(np.quantile(score, np.linspace(0.5, 0.995, 100))):
        m = metrics(score >= limit, tired)
        if m["false_alerts_per_week"] <= MAX_FALSE_ALERTS_PER_WEEK and m["f1"] > best_f1:
            best, best_f1 = float(limit), m["f1"]
    return best


def run_once(gen: GeneratorConfig, seed: int, det: DetectorConfig | None = None) -> dict:
    det = det or DetectorConfig()
    data = generate(gen, seed)
    train, val, test = split_users(gen.n_users, seed)
    first = det.baseline_min_days  # the first five days only build the baseline

    z = personal_z(daily_features(data, det), det)
    hours = hours_rules(data, det).astype(float)
    signal = fatigue_score(z, det)
    tired = data.tired[:, first:]

    # BOND rules: typing and mouse plus the hours rules (FR-13). The weight of the hours
    # rules is chosen on the training group, the threshold on the validation group.
    def train_f1(weight: float) -> float:
        score = (signal + weight * hours)[train][:, first:]
        return metrics(score >= pick_threshold(score, tired[train]), tired[train])["f1"]

    weight = max((0.0, 0.1, 0.2, 0.4), key=train_f1)

    # Isolation Forest sees the same inputs but no labels and no direction.
    table = np.concatenate([np.nan_to_num(z), hours[..., None]], axis=-1)[:, first:]
    forest = IsolationForest(n_estimators=100, random_state=seed)
    forest.fit(table[train].reshape(-1, table.shape[-1]))
    unusual = -forest.score_samples(table.reshape(-1, table.shape[-1])).reshape(tired.shape)

    scores = {
        "hours_rules": hours[:, first:],
        "zscore_rules": (signal + weight * hours)[:, first:],
        "isolation_forest": unusual,
    }
    result = {}
    for name, score in scores.items():
        limit = pick_threshold(score[val], tired[val])
        result[name] = metrics(score[test] >= limit, tired[test])
    return result


def run_all(gen: GeneratorConfig, shifts=SHIFTS, seeds=SEEDS) -> list[dict]:
    rows = []
    for shift in shifts:
        runs = [run_once(replace(gen, shift=shift), seed) for seed in seeds]
        for name in runs[0]:
            row = {"shift": shift, "detector": name}
            for key in runs[0][name]:
                values = [r[name][key] for r in runs]
                row[key] = round(float(np.mean(values)), 4)
                row[f"{key}_sd"] = round(float(np.std(values, ddof=1)), 4)
            rows.append(row)
    return rows


def plot(rows: list[dict], path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    style = {
        "zscore_rules": ("Z-score rules", "#1f4e8c", "o"),
        "isolation_forest": ("Isolation Forest", "#b8501f", "s"),
        "hours_rules": ("Hours rules", "#555555", "^"),
    }
    fig, ax = plt.subplots(figsize=(5.2, 2.9))
    for name, (label, color, marker) in style.items():
        part = [r for r in rows if r["detector"] == name]
        x, y = [r["shift"] for r in part], [r["f1"] for r in part]
        ax.errorbar(x, y, [r["f1_sd"] for r in part], color=color, marker=marker, capsize=3)
        ax.annotate(label, (x[-1], y[-1]), (8, 0), textcoords="offset points", color=color,
                    va="center", fontsize=9)  # fmt: skip
    ax.set(xlabel="Shift on a tired day (daily SDs)", ylabel="F1 on test users", ylim=(0, 1))
    ax.set_xlim(-0.05, 2.1)
    ax.set_xticks([r for r in sorted({r["shift"] for r in rows})])
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=220)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path(__file__).parent / "results")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    rows = run_all(GeneratorConfig())
    (args.out / "results.json").write_text(json.dumps(rows, indent=2) + "\n")
    plot(rows, args.out / "f1_by_shift.png")
    for r in rows:
        print(
            f"{r['shift']:.1f}  {r['detector']:<17} P={r['precision']:.2f} R={r['recall']:.2f} "
            f"F1={r['f1']:.2f}±{r['f1_sd']:.2f} false/week={r['false_alerts_per_week']:.2f}"
        )


if __name__ == "__main__":
    main()
