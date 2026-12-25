# ADR-001: Only 5-minute summaries leave the computer

**Status:** accepted
**Related:** FR-09, NFR-01, NFR-02, NFR-03, INT-5, INT-6

## Context

The method needs typing and mouse data. Our interviewees refuse a program that records what they do (INT-5, INT-6).

## Alternatives

| Option | For | Against |
|---|---|---|
| Raw events to the server | Best data for ML | Close to a keylogger; people would not install it |
| Summary every 5 minutes | The screen is up to date; no text can be rebuilt from it | Some detail is lost |
| One summary a day | Most private | The dashboard is always a day late |


## Decision

The agent sends a summary every 5 minutes and drops the raw events. The batch schema rejects unknown fields.

## Consequences

Detail is lost: Naegelin et al. name local aggregation as a limit of their keyboard data. The summaries are still personal data, so consent, export and deletion apply.
