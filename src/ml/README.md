# ML Service

Python service that turns daily features into a risk level with reasons. For now it holds the proof of concept.

## Proof of concept

Question: can a personal baseline of typing and mouse signals find tired days better than rules about hours and breaks, and how large must the change be?

| File | What it does |
| :--- | :--- |
| `poc/config.py` | All settings, fixed before the first full run |
| `poc/generator.py` | Generated 5-minute windows with the fields of `schemas/batch.v1.schema.json` |
| `poc/scoring.py` | Personal baseline, Z-scores, reasons, hours rules |
| `poc/evaluate.py` | 60/20/20 split by person, thresholds, metrics, plot |
| `poc/results/` | Output of the last run |

```bash
make setup                       # from the repository root
cd src/ml
../../.venv/bin/python -m pytest          # 16 tests
../../.venv/bin/python -m poc.evaluate    # about 10 seconds, writes poc/results
```

On Windows the interpreter is `..\..\.venv\Scripts\python`.

**Limits.** The data is generated from our own assumptions, so the results are no evidence about real fatigue. All seven signals move together on a tired day, which makes the task easier than in life. The Z-score is computed on daily means of the windows; FR-12 also asks for a Z-score of each window, and `zscore()` is the same function for both. Decision and numbers: [ADR-003](../../docs/adr/ADR-003-rules-first.md).
