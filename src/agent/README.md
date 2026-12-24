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

Raw events are never written to disk. The agent does not start capture by itself until the consent check (BURN-34) is ready. To see that capture works on your computer, count events for 10 seconds:

```bash
../../.venv/bin/python -m bond_agent check-input --seconds 10
```

On macOS first allow your terminal in System Settings > Privacy & Security, both in Accessibility and in Input Monitoring. Without it macOS sends no events and the agent logs a warning. On Linux live capture is not supported: `pynput` is not installed there, but tests and replay work.

**Replay mode** reads events from a file, so tests always give the same result: `check-input --replay events.jsonl`. The format is described in [`bond_agent/replay.py`](bond_agent/replay.py).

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
