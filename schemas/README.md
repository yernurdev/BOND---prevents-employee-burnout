# Batch schema

[`batch.v1.schema.json`](batch.v1.schema.json) is the contract between the desktop agent and the API Gateway: the JSON the agent sends to `POST /api/v1/batches` every 5 minutes. It uses JSON Schema draft 2020-12.

The agent (Python) checks each batch before sending it. The gateway (Go) checks it again and rejects anything that does not match (NFR-03).

## What the schema guarantees

- **No unknown fields anywhere.** Every object has `additionalProperties: false`, so typed text, key codes, raw events, window titles or URLs cannot be added to a batch (FR-01, FR-09, NFR-01–NFR-03).
- **Categories are a fixed list.** `category_minutes` accepts only `Development`, `Communication`, `Documents`, `Browser`, `Meetings`, `Other` as keys, so a process name or URL cannot be sent as a key (FR-06).
- **Consent:** a signal that is turned off is sent as `null` (FR-39).
- **Outside working hours** (`outside_working_hours: true`), all typing, mouse and app fields must be `null` (FR-44).
- **Too little data:** `insufficient` is `true` exactly when `active_seconds < 30` (FR-10).
- **Formats:** `batch_id` is a lower-case UUID, `pseudo_user_id` is `u_` + hex, `start` is UTC on a 5-minute boundary.

Checks the schema cannot do, so the gateway does them in code: `batch_id` was not seen before (NFR-10), and every window `start` falls on `day.date` in some time zone (UTC−12 to UTC+14): the date is local, the start is UTC, and the batch has no time zone.

## Changing the schema

Adding, removing or renaming a field is a contract change: create `batch.v2.schema.json`, set `schema_version` to 2, and keep v1 until all agents are updated. Patterns must use syntax that Go (RE2) and Python (`re`) read the same way: write `[0-9]`, not `\d`, and do not use lookarounds. Python's `$` also matches before a trailing newline, so fixed-length strings have `maxLength` as well.

## Examples

[`examples/batch/valid`](examples/batch/valid) must be accepted, [`examples/batch/invalid`](examples/batch/invalid) must be rejected. Each invalid example is the valid `01-typical-one-window` with **one** change, named after what it breaks:

| Prefix | What it checks |
| :--- | :--- |
| `privacy-…` | Text, key codes, raw events, titles, process names, URLs or an e-mail cannot be sent |
| `missing-…`, `wrong-…`, `empty-…`, `too-many-…`, `windows-not-array` | Required fields and structure |
| `number-as-string`, `negative-…`, `…-over-…`, `…-fraction`, `dwell-missing-var`, `break-shorter-…` | Types and value ranges |
| `start-…`, `date-…`, `newline-after-…` | Time and ID formats, including the trailing-newline case where Go and Python could disagree |
| `rule-…` | FR-10 (`insufficient`) and FR-44 (outside working hours) |

## Running the contract tests

Go and Python read the same schema and the same examples and must give the same answer for each file.

```bash
# Go (santhosh-tekuri/jsonschema)
cd tests/contract/go && go test ./...

# Python (jsonschema), from the repository root
python -m venv .venv
.venv/Scripts/python -m pip install -r tests/contract/python/requirements.txt   # macOS/Linux: .venv/bin/python
.venv/Scripts/python -m pytest tests/contract/python
```
