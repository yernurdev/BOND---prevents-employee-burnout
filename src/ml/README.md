# ML Service

Python service that turns daily features into a risk level with reasons. For now it holds the proof of concept.

## Proof of concept

Question: can a personal baseline of typing and mouse signals find tired days better than rules about hours and breaks, and how large must the change be?

| File | What it does |
| :--- | :--- |
| `poc/config.py` | All settings, fixed before the first full run |
| `poc/generator.py` | Generated 5-minute windows of many people |
| `poc/batches.py` | The same days as batch files, see [Test data](#test-data) |
| `poc/scoring.py` | Personal baseline, Z-scores, reasons, hours rules |
| `poc/evaluate.py` | 60/20/20 split by person, thresholds, metrics, plot |
| `poc/results/` | Output of the last run |

```bash
make setup                       # from the repository root
cd src/ml
../../.venv/bin/python -m pytest          # all tests
../../.venv/bin/python -m poc.evaluate    # about 10 seconds, writes poc/results
```

On Windows the interpreter is `..\..\.venv\Scripts\python`.

**Limits.** The data is generated from our own assumptions, so the results are no evidence about real fatigue. All seven signals move together on a tired day, which makes the task easier than in life. The Z-score is computed on daily means of the windows; FR-12 also asks for a Z-score of each window, and `zscore()` is the same function for both. Decision and numbers: [ADR-003](../../docs/adr/ADR-003-rules-first.md).

## Test data

Fake people and working days in the format of [`batch.v1.schema.json`](../../schemas/batch.v1.schema.json), so other parts can be tested without real people:

```bash
cd src/ml
../../.venv/bin/python -m poc.batches --users 5 --days 10
```

It writes one file per person and day to `generated/` (not in git): `generated/<user id>/<date>.json`. Each batch is checked against the schema before it is saved.

| Option | Default | What it does |
| :--- | :--- | :--- |
| `--users`, `--days` | 5, 10 | How many people and working days |
| `--seed` | 1 | The same seed gives the same files, another seed gives other people |
| `--start` | 2026-01-05 | First day, weekends are skipped |
| `--out` | `generated` | Where to save |

A file holds the whole day, while the agent sends a batch every 5 minutes. The backend takes batches only from the person who signed in, so to see data in the dashboard use `make demo`.
