# ADR-002: The baseline is computed on the server in the MVP

**Status:** accepted for the MVP, to be confirmed by the supervisor
**Related:** FR-11, FR-12, FR-16, NFR-06, NFR-07, INT-6

## Context

Interviewees want their data to stay on the device (INT-6). The agent must stay light (NFR-06, NFR-07).

## Alternatives

| Option | For | Against |
|---|---|---|
| On the server | Light agent; one copy of the rules; the dashboard works from any browser | Personal summaries leave the computer |
| On the computer | What the interviewees asked for | Heavier agent; rules must be updated on every computer; no web dashboard without extra work |


## Decision

The server computes the baseline and the Z-scores in the MVP. In the pilot no server is used: the scoring code runs on each person's own computer.

## Consequences

This does not fully give our interviewees what they asked for, and the consent screen has to say so. The scoring code in `src/ml/poc/scoring.py` has no server dependency, so it can move into the agent (FR-16).
