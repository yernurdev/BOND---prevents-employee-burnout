# ADR-003: Rules first, ML only if it is better

**Status:** accepted, to be repeated on real data
**Related:** FR-13, FR-15, FR-30, NFR-17, NFR-19

## Context

We have no labelled data. Every level must come with a reason (FR-30).

## Alternatives

We compared three detectors in `src/ml/poc` on generated data: 200 people, 40 working days, 5 seeds. The settings in `config.py` were fixed before the first full run and not changed after it. LightGBM needs labels we do not have, so it was not tested.

| Shift | Detector | Precision | Recall | F1 (SD) | False alerts per week |
|---|---|---|---|---|---|
| 0.0 | Hours rules | 0.31 | 0.26 | 0.28 (0.01) | 0.31 |
| 0.0 | Z-score rules | 0.20 | 0.29 | 0.23 (0.03) | 0.62 |
| 0.0 | Isolation Forest | 0.15 | 0.31 | 0.20 (0.02) | 0.88 |
| 0.5 | Hours rules | 0.31 | 0.26 | 0.28 (0.01) | 0.31 |
| 0.5 | Z-score rules | 0.40 | 0.44 | 0.41 (0.02) | 0.37 |
| 0.5 | Isolation Forest | 0.18 | 0.40 | 0.25 (0.02) | 0.96 |
| 1.0 | Hours rules | 0.31 | 0.26 | 0.28 (0.01) | 0.31 |
| 1.0 | Z-score rules | 0.64 | 0.67 | 0.66 (0.02) | 0.20 |
| 1.0 | Isolation Forest | 0.28 | 0.44 | 0.34 (0.03) | 0.59 |
| 1.5 | Hours rules | 0.31 | 0.26 | 0.28 (0.01) | 0.31 |
| 1.5 | Z-score rules | 0.81 | 0.79 | 0.80 (0.02) | 0.10 |
| 1.5 | Isolation Forest | 0.39 | 0.56 | 0.46 (0.02) | 0.46 |


## Decision

The first version uses Z-score rules together with the hours rules. Isolation Forest stays in the evaluation as a comparison.

## Consequences

The data comes from our own assumptions, so these numbers are no evidence about real fatigue. They are also optimistic: on a tired day all seven signals move together in the expected direction. If typing does not change at all, the Z-score rules are worse than counting hours. We repeat the comparison on SWELL-KW and in the pilot, and the decision may change.
