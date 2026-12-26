# Desktop agent

Python 3.11+ program on the employee's computer. It reads keyboard and mouse timing, builds 5-minute features and sends them to the gateway. Raw events and typed text never leave the computer.

Architecture: [section 3.1](../../docs/architecture.md#31-desktop-agent-python-packaged-with-pyinstaller).

## Run

From the repository root:

```bash
make setup PYTHON=python3.12      # any Python 3.11+
cp config/.env.example .env
cd src/agent
../../.venv/bin/python -m bond_agent consent   # read what is collected and agree
../../.venv/bin/python -m bond_agent           # collect and send until Ctrl+C
```

The backend must run ([README](../../README.md#first-start)). The agent asks for the e-mail and password of the account; the test accounts are in [src/backend/README.md](../backend/README.md#database). A window is sent when it closes, every 5 minutes, and when the agent stops.

On Windows the interpreter is `..\..\.venv\Scripts\python`.

## Consent

Before consent the agent does not listen to the keyboard or mouse, does not connect to the server and creates no batch (FR-31). `bond-agent consent` shows what is collected and who can see it; only the answer `yes` counts. The text and its version are in [`bond_agent/consent.py`](bond_agent/consent.py): with a new version everybody is asked again.

The button **Stop collecting** on the page **Your data** of the dashboard stops the agent without the terminal. The agent asks the server every 3 seconds; after a stop it no longer listens, drops the open window and deletes unsent batches (FR-34). **Start again** turns it back on, no restart needed. Without a connection the agent keeps the last known answer.

`bond-agent consent --withdraw` removes the consent itself and also works while the agent runs. Capture stops within about a second, the open window is dropped and unsent batches are deleted (FR-34). Data that is already on the server stays there: delete it on the page **Your data** of the dashboard (FR-33).

If another account signs in on the same computer, the consent of the first person is removed and the agent asks for a new one.

## Keyboard and mouse capture

A key is stored only as its press time, release time and class: `correction` (Backspace, Delete) or `other`. The event has no field for a character or a key code (FR-01). While a key is held down, its code stays in memory to find the matching release, then it is dropped. For the mouse, moves (at most 100 per second), clicks and scrolls are recorded.

Raw events are never written to disk. To see that capture works on your computer, listen for 10 seconds and print the event counts and features:

```bash
../../.venv/bin/python -m bond_agent check-input --seconds 10
```

On macOS first allow your terminal in System Settings > Privacy & Security > Input Monitoring, then restart it. Accessibility is not needed. Without it macOS sends no events and the agent logs a warning. On Linux live capture is not supported: `pynput` is not installed there, but tests and replay work.

**Replay mode** reads events from a file, so tests always give the same result: `check-input --replay events.jsonl`. The format is described in [`bond_agent/replay.py`](bond_agent/replay.py).

## Window switches

Once a second [`bond_agent/switches.py`](bond_agent/switches.py) asks the system for the number of the active window (`GetForegroundWindow` on Windows, `CGWindowListCopyWindowInfo` on macOS) and compares it with the last one (FR-05). The number stays in memory. App names, titles and URLs are never read, and macOS needs no extra permission. A window that was in front for less than a second can be missed. On Linux the field is `null`.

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
| `window_switches` | How often the active window changed |
| `mouse_direction_changes` | Turns of more than 45°, measured on steps of at least 5 px |

The limits are constants at the top of [`bond_agent/features.py`](bond_agent/features.py). They are our starting values, to be checked on pilot data.

## Local store and sending

[`bond_agent/batch.py`](bond_agent/batch.py) puts every closed window in a batch of the format [`batch.v1.schema.json`](../../schemas/batch.v1.schema.json) and saves it in one SQLite file, `agent.db`. Only the current user of the computer can read the file. [`bond_agent/sender.py`](bond_agent/sender.py) sends the batches in the background, the oldest first.

| Answer of the server | What the agent does |
| :--- | :--- |
| 202 | Deletes its copy |
| 400 | Deletes its copy and logs the batch ID: this batch would never be accepted |
| 401 | Signs in again and repeats |
| Anything else, or no connection | Keeps the batch and tries again after 5 s, then 10 s, up to 5 minutes |

A batch keeps its `batch_id` when it is sent again, so the server does not count it twice. Batches that could not be sent for 7 days are deleted (NFR-10).

The day summary in a batch is built from the active windows of the local day. A break is at least one window without any input, so lengths are in steps of 5 minutes (FR-07). Working hours are not in the settings yet, so `outside_working_hours` is always `false`.

## Settings

| Variable | Default | Meaning |
| :--- | :--- | :--- |
| `AGENT_GATEWAY_URL` | `http://localhost:8080/api/v1` | Gateway API. Must be `https` outside localhost (NFR-11) |
| `AGENT_BATCH_INTERVAL_SECONDS` | `300` | Window length. Must divide an hour |
| `AGENT_DATA_DIR` | see below | Folder of the local store |
| `AGENT_EMAIL`, `AGENT_PASSWORD` | empty | Only for test accounts |
| `LOG_LEVEL` | `info` | `debug`, `info`, `warning` or `error` |

Default folder of the local store: `~/Library/Application Support/BOND` on macOS, `%LOCALAPPDATA%\BOND` on Windows.

## Logs

Logs never contain what the user types (NFR-01). Exceptions are logged as type and place in the code, without their text. Messages of third-party libraries are hidden, only their source is shown. This is done in [`bond_agent/log.py`](bond_agent/log.py), so always log through it.

## Tests

```bash
cd src/agent
../../.venv/bin/python -m pytest
../../.venv/bin/python -m ruff check . && ../../.venv/bin/python -m ruff format --check .
```

Or `make test` and `make lint` for all modules.
