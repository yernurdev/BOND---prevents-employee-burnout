# Desktop agent

Python 3.11+ program on the employee's computer. It reads keyboard and mouse timing, builds 5-minute features and sends them to the gateway. Raw events and typed text never leave the computer.

Architecture: [section 3.1](../../docs/architecture.md#31-desktop-agent-python-packaged-with-pyinstaller).

## Run

From the repository root:

```bash
make setup PYTHON=python3.12      # any Python 3.11+
cp config/.env.example .env
cd src/agent && ../../.venv/bin/python -m bond_agent
```

On Windows the interpreter is `..\..\.venv\Scripts\python`. Stop the agent with Ctrl+C.

## Keyboard and mouse capture

A key is stored only as its press time, release time and class: `correction` (Backspace, Delete) or `other`. The event has no field for a character or a key code (FR-01). While a key is held down, its code stays in memory to find the matching release, then it is dropped. For the mouse, moves (at most 100 per second), clicks and scrolls are recorded.

Raw events are never written to disk. The agent does not start capture by itself until the consent check (BURN-34) is ready. To see that capture works on your computer, listen for 10 seconds and print the event counts and features:

```bash
../../.venv/bin/python -m bond_agent check-input --seconds 10
```

On macOS first allow your terminal in System Settings > Privacy & Security > Input Monitoring, then restart it. Accessibility is not needed. Without it macOS sends no events and the agent logs a warning. On Linux live capture is not supported: `pynput` is not installed there, but tests and replay work.

**Replay mode** reads events from a file, so tests always give the same result: `check-input --replay events.jsonl`. The format is described in [`bond_agent/replay.py`](bond_agent/replay.py).

## 5-minute features

[`bond_agent/aggregator.py`](bond_agent/aggregator.py) collects events until the window is over, computes the features and drops the raw events (FR-09). Windows start on fixed UTC marks (10:00, 10:05, ...). A window without any input is skipped. Field names and units are the ones of the batch schema.

| Feature | How it is computed |
| :--- | :--- |
| `active_seconds` | Seconds of the window with at least one key or mouse event |
| `insufficient` | `true` when `active_seconds` is under 30 (FR-10) |
| `keys_per_min`, `mouse_events_per_min` | Number of events divided by the window length |
| `dwell_ms` | How long a key is held: mean and variance. Longer than 2 s is not counted |
| `flight_ms` | From the release of a key to the press of the next: mean and variance. Overlapping keys count as 0, pauses over 2 s are not counted |
| `correction_rate` | Share of Backspace and Delete among all keys |
| `mouse_speed_px_s` | Distance divided by the time in motion. Gaps over 0.5 s and jumps of the cursor (over 50,000 px/s) are not motion |
| `mouse_direction_changes` | Turns of more than 45°, measured on steps of at least 5 px |

The limits are constants at the top of [`bond_agent/features.py`](bond_agent/features.py). They are our starting values, to be checked on pilot data.

## Settings

| Variable | Default | Meaning |
| :--- | :--- | :--- |
| `AGENT_GATEWAY_URL` | `http://localhost:8080/api/v1` | Gateway API. Must be `https` outside localhost (NFR-11) |
| `AGENT_BATCH_INTERVAL_SECONDS` | `300` | Window length. Must divide an hour |
| `LOG_LEVEL` | `info` | `debug`, `info`, `warning` or `error` |

## Logs

Logs never contain what the user types (NFR-01). Exceptions are logged as type and place in the code, without their text. Messages of third-party libraries are hidden, only their source is shown. This is done in [`bond_agent/log.py`](bond_agent/log.py), so always log through it.

## Tests

```bash
cd src/agent
../../.venv/bin/python -m pytest
../../.venv/bin/python -m ruff check . && ../../.venv/bin/python -m ruff format --check .
```

Or `make test` and `make lint` for all modules.
