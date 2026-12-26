# Backend

One Go service ([ADR-004](../../docs/adr/ADR-004-one-go-service.md)). How to start it: [README](../../README.md#first-start).

## Packages

| Package | What it does |
| :--- | :--- |
| `main.go` | Start: settings, database, server, clean stop |
| [`config`](config) | Settings from the environment |
| [`db`](db) | Migrations and test accounts; `dbtest` gives tests an empty database |
| [`gateway`](gateway) | HTTP API. Calls `telemetry` and `tasks` |
| [`telemetry`](telemetry) | Windows, baselines, summaries |
| [`tasks`](tasks) | Task order |

`gateway`, `telemetry` and `tasks` each use only their own database schema. `telemetry` and `tasks` do not import `gateway`.

Errors are always `{"error": "code"}`, for example `{"error": "not_found"}`. Logs are JSON and never hold an IP address, a URL with parameters, headers or a body.

## Login

| Endpoint | Body | Answer |
| :--- | :--- | :--- |
| `POST /api/v1/auth/login` | `{"email", "password"}` | `{"access_token", "token_type": "Bearer", "expires_in": 900}` |
| `POST /api/v1/auth/refresh` | the cookie | A new access token, same answer as login |
| `POST /api/v1/auth/logout` | the cookie | 204, the cookie does not work any more |
| `GET /api/v1/me` | – | `{"user_id", "email", "role"}` of the caller |

All endpoints except `/auth/*` and `/healthz` need the header `Authorization: Bearer <access_token>` (NFR-12). The token is a JWT valid for 15 minutes; the agent logs in again after that. The dashboard sends `"remember": true` at login and gets a refresh token for 7 days in an httpOnly cookie; the database has only its hash. It holds only the pseudonymous ID and the role. `user_id` is the value the agent puts in a batch.

| Status | Code | When |
| :--- | :--- | :--- |
| 400 | `invalid_request` | The body is not valid |
| 401 | `invalid_credentials` | Wrong e-mail or password |
| 401 | `unauthorized` | No token, or it is wrong or expired: log in again |
| 503 | `database_unavailable` | Try again later |

## Batches

`POST /api/v1/batches` takes one batch in the format of [`batch.v1.schema.json`](../../schemas/batch.v1.schema.json), at most 1 MiB. `gateway` checks it, `telemetry` stores it.

| Status | Body | What the agent does |
| :--- | :--- | :--- |
| 202 | `{"status": "saved"}` | Deletes its copy |
| 202 | `{"status": "duplicate"}` | Deletes its copy: this `batch_id` is already stored |
| 400 | `{"error": "invalid_batch"}` | Does not send it again: it will never be accepted. To see the reason, check the batch against the schema on the computer |
| 401 | `{"error": "unauthorized"}` | Logs in and sends it again |
| 403 | `{"error": "not_your_batch"}` | `pseudo_user_id` is not the `user_id` from `/me` |
| 503 | `{"error": "database_unavailable"}` | Keeps it and sends it again later |

If two batches with different IDs have the same window, the first version of the window stays.

The schema is copied to `gateway/`, because Go can only embed files of its own module. After a change run `cp schemas/batch.v1.schema.json src/backend/gateway/`; a test fails if the files differ.

## Daily summary

`GET /api/v1/me/summary` returns the last day with data. The dashboard should ask for its own local day, `?date=2026-10-23`, because the server does not know the time zone of the user. A wrong date gives 400 `invalid_date`.

```json
{
  "date": "2026-10-23",
  "updated_at": "2026-10-23T10:10:02Z",
  "active_min": 80,
  "session_lengths_min": [50, 30],
  "break_lengths_min": [10],
  "after_hours_min": 0,
  "category_min": {"Development": 60, "Communication": 20},
  "enough_data": true,
  "signals": {
    "keys_per_min": 58.2, "dwell_ms": 96.1, "flight_ms": 204.7, "correction_rate": 0.083,
    "mouse_speed_px_s": 412, "mouse_direction_changes": 37, "window_switches": 6
  },
  "calibration": {"days": 3, "days_needed": 5}
}
```

| The dashboard gets | It shows |
| :--- | :--- |
| `updated_at` is `null` | No data for this day; `date` is `null` too if the user has no data at all and no `date` was asked for |
| `calibration.days` < `days_needed` | *Calibrating*, with the numbers of the day but no risk level (FR-11) |
| `enough_data` is `false` | *Insufficient data*: less than 12 usable windows, one hour (FR-10) |
| `category_min` or a signal is `null` | No data, or the employee turned it off (FR-39) |

`signals` are means over the usable windows: in working hours and with at least 30 active seconds. A day counts for the calibration if it is before `date` and has enough data. There is no risk level yet: it comes with the baseline (BURN-40) and the ML Service.

## Trend and windows

| Endpoint | Answer |
| :--- | :--- |
| `GET /api/v1/me/trend?to=2026-10-23&days=30` | `{"days": [...]}`, oldest first, at most 90 days. Each day has `date`, `active_min`, `session_lengths_min`, `break_lengths_min`, `enough_data` and `signals`. Days without data are left out |
| `GET /api/v1/me/windows?date=2026-10-23` | `{"windows": [...]}`, the 5-minute windows of that day: `start` in UTC, `active_seconds`, `insufficient` and the signals |

Both take the user from the token. A wrong parameter gives 400 `invalid_date` or `invalid_days`.

## Team

`GET /api/v1/team/trend?to=2026-10-23&days=28` is for `manager` (their team) and `hr_admin` (all teams), others get 403 `forbidden`. It returns `name`, `members`, `min_people` and `days` with averages per person: `active_min`, `longest_min`, `breaks`, `after_hours_min`. Only employees count, not the manager. A day with fewer than 5 active people has `"enough": false` and no numbers (FR-22). There are no user IDs in the answer.

## Stop collecting

| Endpoint | Who calls it | What it does |
| :--- | :--- | :--- |
| `GET /api/v1/me/collection` | dashboard | `stopped`, `agent_online` (seen in the last 15 seconds), `agent_collecting` |
| `PUT /api/v1/me/collection` | dashboard | `{"stopped": true}` stops, `false` starts again (FR-34) |
| `POST /api/v1/me/agent` | agent, every 3 seconds | `{"collecting": true}`, the answer has `stopped` |
| `POST /api/v1/devices/link` | agent, no token | `{"os": "macos", "consent_version": 4}`, the answer has `url` for the browser and `secret`, both work for 10 minutes |
| `POST /api/v1/devices/approve` | dashboard | the button **Agree and start**: `{"code", "consent_version"}`. Also turns collecting back on |
| `POST /api/v1/devices/pair` | agent, no token | `{"secret"}`: 202 while nobody agreed, then `device_token`, once |
| `POST /api/v1/devices/token` | agent, no token | `{"device_token"}`, the answer is the same as after a login. This token is only for `/me`, `/me/agent` and `/batches` |

While it is stopped, `POST /batches` answers 409 `collection_stopped`, so nothing new is stored even from an agent that has not noticed yet.

## Delete my data

`DELETE /api/v1/me/data` removes all batches and windows of the caller and answers 204 (FR-33). The account stays.

## New endpoints

New endpoints go in the `api` group in [`gateway.go`](gateway/gateway.go), which checks the token. `caller(c)` returns the ID and the role.

## Database

Migrations are in [`db/migrations`](db/migrations) and run when the backend starts. To change the database, add a file with the next number. Do not edit a migration that is already in `main`: databases that have it will not run it again.

With `SEED_TEST_USERS=true` the backend also adds test accounts. The password is public, so keep it `false` on any server with data of real people.

| E-mail | Role | Password |
| :--- | :--- | :--- |
| `employee@bond.test` | employee | `bond-test` |
| `employee2@bond.test` to `employee6@bond.test` | employee | `bond-test` |
| `manager@bond.test` | manager | `bond-test` |
| `hr@bond.test` | hr_admin | `bond-test` |

## Tests

The tests that save data create an empty database, run the migrations in it and drop it. Without `TEST_DATABASE_URL` they are skipped.

```bash
export TEST_DATABASE_URL='postgres://USER:PASSWORD@localhost:5432/bond_db'   # values from .env
go test ./...
```

The restart test kills PostgreSQL and the backend while batches are being sent, starts them again and checks that every batch answered with 202 is still stored with all its windows (NFR-10). It uses its own temporary database and takes about a minute. From the repository root:

```bash
python tests/integration/restart_test.py
```
