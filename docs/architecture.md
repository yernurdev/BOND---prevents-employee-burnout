# BOND: Architecture (draft)

## 0. MVP version (December 2026)

This document was written in October as the target architecture. The MVP is simpler (`adr/ADR-004-one-go-service.md`). Where they differ, this section and the decision records are right:

| October target | MVP |
| :--- | :--- |
| API Gateway, Telemetry Service and Task Service as three services | One Go service with the packages `gateway`, `telemetry`, `tasks`; one PostgreSQL schema per package |
| gRPC and Protocol Buffers between services | Function calls inside the Go service; REST/JSON to the ML Service |
| NATS JetStream keeps the batches | The batch is saved before the server answers 202; unsent batches wait in the agent |
| WebSocket for alerts and commands | Alerts come with the answer to a batch |
| Pairing by code (FR-38) | The user signs in to the agent; pairing is Should |

Privacy rules: [`privacy-data-flow.md`](privacy-data-flow.md). Requirements FR-38 to FR-47 are now in [`BOND_Requirements.md`](BOND_Requirements.md).

![Components of the MVP](../diagrams/export/component.png)

![From typing to an alert](../diagrams/export/sequence-batch-to-alert.png)

![Deployment](../diagrams/export/deployment.png)

![Data model](../diagrams/export/data-model.png)

## 1. Overview (October target)

BOND is a client-server system.

- **On the employee's computer**, a Python desktop agent reads input timing from the operating system and turns it into 5-minute aggregated features. It keeps them in a local store and sends them to the server. Its tray icon handles consent, pause, deletion and alerts.
- **On the BOND server**, a Go API Gateway receives the batches and puts them on NATS JetStream. The Go Telemetry Service keeps each person's baseline, computes Z-scores and asks the Python ML Service for the daily risk indicator with reasons. The Go Task Service suggests a task order from a Jira/Linear mock. Everything runs in Docker Compose with PostgreSQL (one schema per service) and NATS.
- **The React web dashboard** shows each employee their own data and shows team leads and HR only group aggregates.

Two trust boundaries shape the design:

| Boundary | What never crosses it |
| :--- | :--- |
| **1. Employee computer** | Raw key and mouse events, key codes, typed text, process names, window titles, URLs. Only 5-minute aggregated features under a pseudonymous ID leave the computer. |
| **2. Server → managers and HR** | Any one person's metrics, timeline or alerts. Team and organisation views show only groups of 5 or more active users. |

![System context](../diagrams/export/system-context.png)

## 2. System context

| Element | Type | Interaction with BOND |
| :--- | :--- | :--- |
| Employee | Actor | Gives or withdraws consent, pauses, deletes data, views own status, gets the summary and alerts. |
| Team lead / HR | Actor | Views team and organisation aggregates (groups of 5+). |
| Administrator | Actor | Manages accounts, organisation thresholds and retention. |
| OS APIs (Windows, macOS) | External system | Input events, active window, idle time. Read by the desktop agent only. |
| Notification channel | External system | OS tray and notification centre for alerts. |
| Task tracker (Jira / Linear) | External system, optional | Read-only. A **mock client** is used in this project. |
| Calendar / communication tools | External system, optional | Busy times could improve alert timing. **Not in the prototype.** |

## 3. Components

### 3.1 Desktop agent (Python, packaged with PyInstaller)

- **pynput** listens to keyboard and mouse events. The agent keeps only timings and reduces each key at once to *correction* (Backspace, Delete) or *other* (FR-01). The active-window process is mapped to a category in memory and then dropped (FR-06).
- Every 5 minutes it builds one **feature window**: input intensity, mean and variance of dwell and flight time, correction rate, mouse speed and direction changes, window switches, minutes per app category and active seconds (FR-02–FR-05, FR-09). Windows with less than 30 active seconds are flagged *insufficient* (FR-10).
- It tracks sessions, breaks and after-hours minutes against the user's working hours (FR-07, FR-08).
- **httpx** sends each batch to the gateway over HTTPS (REST/JSON). Unsent batches wait in an outbox and are retried (NFR-10). The response carries any pending alert for the tray.
- **pystray** provides the tray icon and menu: pause/resume, pause for today, open dashboard, delete my data, withdraw consent (FR-31–FR-34, NFR-14). A small **Tkinter** status window (Python standard library) shows the current state, the latest message and the *Open dashboard* and *Pause for today* buttons, because pystray can show only a menu. Alerts appear as OS notifications (FR-28, FR-29).
- **Agent channel:** after pairing, the agent keeps a WebSocket to the gateway. Every minute it sends a heartbeat with session state only (active minutes, on break, paused, inside or outside working hours). It receives commands from the dashboard: pause, resume, settings and consent changes, and pending alerts (FR-46).
- **Per-category consent:** typing, mouse, app switching and daily check-in can each be turned off. The agent then leaves those fields empty in the batch (FR-39).
- **Working hours:** inside working hours the agent collects all enabled signals. Outside them it records only active minutes per hour, with no typing or mouse features, so that after-hours work can be shown without observing personal time in detail (FR-08, FR-44).
- The agent does nothing before consent and stops at once on pause or withdrawal. It runs as a login item that is restarted if it crashes, and its listeners never block input (NFR-09).
- Optional local-only mode: the agent also computes the baseline and Z-scores on the computer (FR-16).

### 3.2 Local store (employee computer)

A SQLite file (Python standard library) readable only by the OS user. It holds the consent record, settings (working hours, alert limit, do-not-disturb), aggregated windows, the outbox and the last sent batch for the *What BOND collects* view (FR-35). Raw events are never written to it.

### 3.3 Web dashboard (React + TypeScript + Vite)

One single-page app with role-based views. Charts use Recharts, client state uses Zustand, server data uses TanStack Query, and styling uses Ant Design with CSS Modules.

- **Employee view:** today's risk level with its reason, 7- and 30-day trends, work–rest balance, task-order suggestions, alert history, settings, export (FR-17–FR-20, FR-26, FR-30, FR-36). Live updates come over WebSocket (NFR-08).
- **Team lead / HR view:** team counts per risk level, average after-hours minutes, organisation trends. Only groups of 5+ are shown (FR-21, FR-22, FR-24).
- **Onboarding (3 steps):** what BOND does and does not do → what is collected, with a switch for each category → working hours. The agent opens it on first start; collection starts only after the employee agrees (FR-31, FR-39).
- **Employee pages:** Dashboard (state, hours focused, breaks, after-hours minutes, break nudge, 7-day chart), Trend (fatigue index against the baseline band, 7/30 days), alert details (*Why am I seeing this?*, *What might help*, *Does this match how you feel?*, dismiss, snooze), optional daily check-in, Privacy & data (category switches, pause, download, delete, consent history) (FR-40–FR-43, FR-47).
- **Manager pages:** Team overview (share of Healthy / Elevated / High, % elevated over 6 weeks) and the after-hours heatmap (FR-21, FR-22, FR-45). Teams with fewer than 5 active people are listed as *not enough people* and cannot be opened.
- **HR pages:** Support requests, organisation trends. **HR / Admin only:** Admin settings (retention period, minimum group size not below 5, consent and audit log export). Managers do not see the Admin tab (NFR-12).
- UI level names *Healthy / Elevated / High* map to the requirement levels *low / medium / high*.

### 3.4 API Gateway (Go, Gin)

The single entry point for the agent and the dashboard. It provides REST/JSON and WebSocket over TLS, JWT authentication and role checks on every endpoint (NFR-11, NFR-12, NFR-13). An access token is valid for 15 minutes; a refresh token, valid for 7 days, is used to get a new one (NFR-12). No endpoint returns another person's data to any role (FR-23). It validates every batch against the batch schema (NFR-03), publishes it to NATS JetStream, and calls the internal services over gRPC.

It also owns:

- **Device pairing:** the agent asks for a one-time link and opens it in the browser. The user reads the consent text and presses **Agree and start**; the agent gets a device token linked to the user (FR-31, FR-38). Agent tokens can send data but not read or delete it.
- **Agent access tokens:** the device token is not used to call the API. The agent sends it to `POST /api/v1/devices/token` and gets a JWT access token valid for 15 minutes, like every other client (NFR-12). It uses this JWT for batches, data deletion and the WebSocket, and asks for a new one shortly before it expires. If the employee unlinks the device, the gateway marks the device token as revoked, so the agent cannot get a new JWT and loses access within 15 minutes at most.
- **Agent channel:** the WebSocket hub that relays dashboard commands to the agent and agent heartbeats to the dashboard (FR-46).
- **Consent and audit log:** an append-only log of consent changes, pauses, settings and admin configuration changes. Employees see their own history; HR / Admin can export the log, which holds events and never metrics (FR-40).
- **Support requests:** created only when the employee presses *Talk to someone — request support*. The request holds the employee's name, a snapshot of the state at that moment and an optional note, and is visible only to HR. HR can add a private note and mark it *followed up*. The employee can withdraw it. This is the only path by which person-level information reaches anyone else, and it is always started by the employee (FR-41).

### 3.5 Telemetry Service (Go, pgx)

- Consumes batches from NATS and stores the windows.
- Builds the personal baseline (first 5 working days, then a rolling 4 weeks) and per-window Z-scores (FR-11, FR-12).
- Builds daily features and calls the ML Service over gRPC for the risk result (FR-13, FR-14).
- Produces the daily summary and alerts. It applies the daily limit, snooze and do-not-disturb (FR-26, FR-28, FR-29, NFR-15).
- Writes team aggregates only for groups with at least 5 active users (FR-21, FR-22).
- Builds the **after-hours heatmap** per team (day of week × hour). Each cell is shown only if at least 5 people contributed to it; otherwise it is hidden (FR-45).
- Stores **self-reports**: daily check-in answers and *Does this match how you feel?* replies. They are visible only to the employee and are used as labels for evaluation and model training only with consent (FR-42, FR-43).
- Handles deletion and the retention period.

### 3.6 Task Service (Go)

Reads tasks from the Jira/Linear mock client. Gets the user's high-focus intervals from the Telemetry Service over gRPC and suggests an order: demanding tasks in high-focus hours, routine tasks in lower-energy hours. It is read-only and never writes to the tracker (FR-19, FR-20).

### 3.7 ML Service (Python, FastAPI + gRPC)

- **Feature extraction:** daily features from the windows and Z-scores.
- **Risk model:** transparent rules from a versioned rule file give low / medium / high and the *focus* vs *fatigue* pattern (FR-13, FR-14). Same input and rule file always give the same output (NFR-17). A scikit-learn / LightGBM model, trained in Jupyter, is used only if it beats the rules in the evaluation (FR-15, NFR-19).
- **Fatigue index:** an internal 0–100 score and the personal baseline band for the Trend chart. The index is never shown as a headline number; the level and the trend against the band are (FR-47).
- **Explanations:** the 1–3 signals with the largest change, in plain words, without medical terms (FR-30, NFR-16, NFR-18).
- **Self-reports** from check-ins and feedback are used as reference labels in the evaluation (NFR-19).
- FastAPI serves health and evaluation endpoints; the Telemetry Service calls it over gRPC.

### 3.8 Data and infrastructure

- **PostgreSQL** in Docker with a separate schema per service: `gateway`, `telemetry`, `tasks`.
- **NATS JetStream** container carries the 5-minute agent batches from the gateway to the Telemetry Service: stream `TELEMETRY_STREAM`, subject `telemetry.batch.v1`. The batch ID is the message ID, so duplicates are dropped.
- **Docker Compose** starts all server parts with one command (NFR-23).
- **Git monorepo** with a shared `/proto` folder for the gRPC contracts.

## 4. Interfaces

| From → To | Protocol | Main calls / messages |
| :--- | :--- | :--- |
| OS → Desktop agent | pynput listeners, OS window API | key down/up, mouse move/click, active-window change |
| Agent, dashboard → Gateway | REST/JSON over HTTPS | `POST /api/v1/auth/login {email, password}` → JWT access token (15 min); `GET /api/v1/me` → user_id, email, role |
| Desktop agent → Gateway | REST/JSON over HTTPS (httpx) | `POST /api/v1/batches` (response: pending alerts), `DELETE /api/v1/me/data` |
| Dashboard → Gateway | REST/JSON over HTTPS + WebSocket | `GET /api/v1/me/summary`, `GET /api/v1/me/trend?days=7|30`, `GET /api/v1/me/suggestions`, `POST /api/v1/me/alerts/{id}/ack`, `POST /api/v1/me/alerts/{id}/snooze`, `PUT /api/v1/me/settings`, `GET /api/v1/me/export?format=csv|json`, `GET /api/v1/teams/{id}/aggregate`, `GET /api/v1/org/trends`, `PUT /api/v1/admin/thresholds`, `WS /api/v1/ws` |
| Desktop agent ↔ Gateway | WebSocket (wss) | `WS /api/v1/agent`: heartbeat every minute; commands `pause`, `resume`, `update_settings`, `update_consent`; `alert` |
| Desktop agent → Gateway | REST/JSON | `POST /api/v1/devices/link {os, consent_version}` → link for the browser and a secret; `POST /api/v1/devices/pair {secret}` → device token after the user agreed; `POST /api/v1/devices/token {device_token}` → JWT access token (15 min) |
| Dashboard → Gateway (new) | REST/JSON | `POST /api/v1/devices/approve {code, consent_version}`, `GET /api/v1/me/consent-history`, `PUT /api/v1/me/consent`, `POST /api/v1/me/checkins`, `POST /api/v1/me/alerts/{id}/feedback`, `POST /api/v1/me/support-requests`, `DELETE /api/v1/me/support-requests/{id}`, `GET /api/v1/teams/{id}/after-hours`, `GET /api/v1/hr/support-requests`, `PATCH /api/v1/hr/support-requests/{id}`, `GET /api/v1/admin/audit-log/export` |
| Gateway → Telemetry | NATS JetStream | subject `telemetry.batch.v1` |
| Gateway → Telemetry | gRPC + Protobuf | `GetSummary`, `GetTrend`, `GetTeamAggregate`, `GetAfterHoursHeatmap`, `SaveSelfReport`, `GetStateSnapshot`, `DeleteUserData` |
| Gateway → Task | gRPC + Protobuf | `GetSuggestions` |
| Task → Telemetry | gRPC + Protobuf | `GetFocusIntervals` |
| Telemetry → ML | gRPC + Protobuf | `ScoreDay(DailyFeatures) → RiskResult{level, pattern, reasons[]}` |
| Task → Mock tracker | In-process mock client | `ListTasks(user)`, read-only |

### Batch payload

The full contract is [`schemas/batch.v1.schema.json`](../schemas/batch.v1.schema.json), with valid and invalid examples and a contract test that Go and Python must both pass (see [`schemas/README.md`](../schemas/README.md)). A typical batch:

```json
{
  "batch_id": "0b7f6c1e-3a52-4c1d-9e0f-6a7b8c9d0e1f",
  "pseudo_user_id": "u_8f3a2b1c9d0e",
  "schema_version": 1,
  "windows": [
    {
      "start": "2026-10-23T10:05:00Z",
      "active_seconds": 241,
      "insufficient": false,
      "outside_working_hours": false,
      "keys_per_min": 58.2,
      "dwell_ms": {"mean": 96.1, "var": 210.4},
      "flight_ms": {"mean": 204.7, "var": 1830.2},
      "correction_rate": 0.083,
      "mouse_events_per_min": 140.5,
      "mouse_speed_px_s": 412.0,
      "mouse_direction_changes": 37,
      "window_switches": 6,
      "category_minutes": {"Development": 4, "Communication": 1}
    }
  ],
  "day": {"date": "2026-10-23", "session_lengths_min": [50, 30], "break_lengths_min": [10], "after_hours_min": 0}
}
```

A signal turned off by the employee is sent as `null` (FR-39); outside working hours all typing, mouse and app fields are `null` (FR-44). There is no field for single events, text, process names, titles or URLs, and unknown fields are rejected (NFR-01–NFR-03).

## 5. Data model sketch

| Schema / table | Main columns | Notes |
| :--- | :--- | :--- |
| `gateway.users` | id, email, password_hash, role, team_id, pseudo_user_id | bcrypt/Argon2 hash (NFR-13). The only place that links a name to the pseudonymous ID. |
| `gateway.teams` | id, name, department | |
| `gateway.thresholds` | key, value | min_group_size (≥ 5, checked by the server), retention_days, break_minutes |
| `gateway.devices` | id, user_id, token_hash, os, paired_at, last_seen, revoked_at | Device pairing (FR-38). A revoked device token cannot be exchanged for a JWT. |
| `gateway.consent_events` | id, user_id, at, kind (consent, category on/off, pause, settings, admin change), details | Append-only (FR-40). |
| `gateway.support_requests` | id, user_id, created_at, state_snapshot, note, hr_note, status (open / followed up / withdrawn) | HR only; created only by the employee (FR-41). |
| `telemetry.batches` | batch_id (primary key), pseudo_user_id, received_at, day_date, session_lengths_min, break_lengths_min, after_hours_min | One row per batch, so a repeated batch_id is refused (NFR-10). |
| `telemetry.windows` | pseudo_user_id, window_start, features…, insufficient, batch_id | Deleted after the retention period (90 days by default). |
| `telemetry.baselines` | pseudo_user_id, feature, mean, std, calibrated, updated_at | |
| `telemetry.daily` | pseudo_user_id, date, sessions, breaks, focused_min, after_hours_min, risk_level, pattern, fatigue_index, baseline_low, baseline_high, reasons (jsonb) | Read only through `/me/*`. |
| `telemetry.after_hours_hourly` | team_id, week, weekday, hour, n_people, active_min | Cell shown only when n_people ≥ 5 (FR-45). |
| `telemetry.self_reports` | pseudo_user_id, at, kind (check-in / feedback), value, note | Visible only to the employee (FR-42, FR-43). |
| `telemetry.team_daily` | team_id, date, n_active, n_low, n_medium, n_high, avg_after_hours | Row written only when n_active ≥ 5 (FR-22). |
| `telemetry.alerts` | id, pseudo_user_id, created_at, kind, reason, state (shown / snoozed / dismissed / acknowledged) | Used for the daily limit (FR-29). |
| `telemetry.settings` | pseudo_user_id, summary_time, alert_limit, dnd_until, working_hours | |
| `tasks.suggestions` | pseudo_user_id, date, task_ref, slot, reason | |
| Local SQLite | consent, settings, windows, outbox, last_batch | On the employee computer only. |

## 6. Key decisions

These decisions follow the stack fixed in BURN-7.

| # | Decision | Reason | Related |
| :--- | :--- | :--- | :--- |
| D1 | Desktop agent in Python (pynput, pystray, httpx), packaged with PyInstaller | One language with the ML side, mature input and tray libraries, one installer per OS (NFR-21). Python memory use is the main risk for NFR-07 and is measured in the first prototype. | BURN-7 |
| D2 | Aggregate on the computer every 5 minutes; send features only | Privacy by design and data minimisation (NFR-01–NFR-03, NFR-24). | BURN-9 |
| D3 | Baseline and Z-scores in the Telemetry Service by default; local-only mode as an option | Keeps the agent light. Interviews asked for local processing, so local-only mode (FR-16) is kept as Should. Final choice to be agreed with the supervisor. | BURN-8, BURN-9 |
| D4 | REST/JSON outside, gRPC + Protobuf inside, NATS JetStream for batches | Simple clients, typed internal contracts in a shared `/proto` folder, asynchronous ingestion without lost or duplicate batches (NFR-08, NFR-10). | BURN-7 |
| D5 | Go services (Gin gateway, pgx telemetry, task service) | Fast, small containers; one schema per service. | BURN-7 |
| D6 | ML Service in Python (FastAPI + gRPC), rules first, LightGBM only if better | Explainable and deterministic scoring (NFR-16, NFR-17, NFR-19). | BURN-7 |
| D7 | One React + TypeScript web dashboard with role-based views | Same code for employees, team leads and HR; the role decides what the gateway returns. | BURN-7 |
| D8 | Team aggregates computed on the server with a minimum group of 5; no person-level endpoint for any role | Interviews and Viva Insights practice (FR-21–FR-23). | BURN-8, BURN-9 |
| D9 | Docker Compose with PostgreSQL and NATS containers | One-command start (NFR-23). | BURN-7 |
| D10 | Agent keeps a WebSocket to the gateway for heartbeat and commands | The web dashboard can pause the agent and show the live break nudge; the agent needs no open port on the computer. | UI |
| D11 | Tray menu with pystray plus a small Tkinter status window | pystray shows only an icon and a menu; Tkinter is in the Python standard library, so no new dependency. | UI |
| D12 | Outside working hours only active minutes per hour are recorded | Keeps after-hours insight (FR-08, FR-45) without detailed observation of personal time. | UI, BURN-9 |
| D13 | Support requests are the only person-level sharing, started by the employee, visible to HR only, with the employee's name | HR can follow up only if it knows who asked; the employee decides. An explicit exception to FR-23. | UI, BURN-8 |
| D14 | The agent exchanges its long-lived device token for a 15-minute JWT and calls the API only with the JWT | Every API call then uses a short-lived JWT, as NFR-12 requires, with no exception for the agent. A stolen JWT works for 15 minutes at most, and unlinking a device takes effect without waiting for the token to expire. Cost: one more endpoint and token renewal in the agent. | NFR-12 |

## 7. Main scenario: from signal to alert

1. The employee installs the agent. On first start it opens the consent page in the dashboard. After the employee agrees, the agent starts collecting (FR-31).
2. pynput delivers key and mouse events. The agent keeps only timings and the *correction / other* class, and maps the active process to a category in memory.
3. After 5 minutes the agent builds one feature window, drops the raw events, saves the window in SQLite and adds it to the outbox (FR-09).
4. httpx sends the batch to the API Gateway. The gateway checks the JWT access token and the batch schema, then publishes the batch to NATS JetStream (NFR-03, NFR-11).
5. The Telemetry Service stores the window. During the first 5 working days it only builds the baseline, and the dashboard shows *calibrating*. After that it computes a Z-score for each feature (FR-11, FR-12).
6. During the day the Telemetry Service builds daily features and calls `ScoreDay` on the ML Service. The answer is `medium`, pattern `fatigue`, with the reasons *corrections +45 % and typing speed −20 % compared with your usual level* (FR-13, FR-14, FR-30).
7. The Telemetry Service checks do-not-disturb and the daily alert limit. If the alert is allowed, it is stored as pending; otherwise it goes into the daily summary (FR-28, FR-29).
8. The gateway sends the alert to the agent over the agent channel, and the agent shows a quiet OS notification with the reason. The dashboard also gets it over WebSocket. The employee acknowledges or snoozes it (FR-26, FR-29).
9. The dashboard updates the trend within 60 seconds of the batch arriving (FR-17, NFR-08).
10. At night the Telemetry Service updates `telemetry.team_daily`. The team lead sees only the count of people at each level, and only if 5 or more were active (FR-21, FR-22).

## 8. Features from the UI design

FR-38 to FR-47 came from the UI design. Their texts, priorities and acceptance criteria are in [`BOND_Requirements.md`](BOND_Requirements.md).

### UI corrections agreed with this architecture

- Onboarding text *"BOND only runs during these hours. It never observes personal time"* changes to: *"Outside these hours BOND only counts active minutes, never your typing or mouse rhythm."*
- Teams with fewer than 5 active people (for example *Design (3)*) are shown as *not enough people* and cannot be opened.
- The Admin tab is visible to HR / Admin only, not to managers.
- The support-request screen says that HR will see the employee's name.
- *Monitoring* is replaced with *data collection* (for example *Enable all data collection*, *Pause data collection*).
- *Breaks taken 2 of 5* needs a defined target (from settings) or shows only the number of breaks.

## 9. Coverage of Must requirements

Every Must requirement from BURN-9 (`docs/BOND_Requirements.md`) is covered by at least one component.

| Requirement | Agent | Local store | Dashboard | Gateway | Telemetry | Task | ML | PostgreSQL / Docker |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| FR-01 key timing, two classes | ● | | | | | | | |
| FR-02 input intensity | ● | | | | | | | |
| FR-03 typing features | ● | | | | | | | |
| FR-05 window switches | ● | | | | | | | |
| FR-07 sessions and breaks | ● | | | | | | | |
| FR-08 after-hours work | ● | ● | | | | | | |
| FR-09 5-min aggregation | ● | ● | | | | | | |
| FR-10 insufficient data | ● | | | | ● | | | |
| FR-11 personal baseline | | | | | ● | | | ● |
| FR-12 Z-scores | | | | | ● | | | |
| FR-13 risk indicator | | | | | ● | | ● | |
| FR-14 focus vs fatigue | | | | | | | ● | |
| FR-17 own trend | | | ● | ● | ● | | | |
| FR-18 work–rest balance | | | ● | ● | ● | | | |
| FR-19 task order | | | ● | ● | | ● | | |
| FR-20 advice only | | | ● | | | ● | | |
| FR-21 team aggregates | | | ● | ● | ● | | | |
| FR-22 group of 5+ | | | ● | ● | ● | | | |
| FR-23 no person-level endpoint | | | | ● | | | | |
| FR-26 daily summary | ● | | ● | | ● | | | |
| FR-28 do not disturb | ● | ● | | | ● | | | |
| FR-29 snooze and limit | ● | | ● | | ● | | | ● |
| FR-30 reason for each alert | ● | | ● | | | | ● | |
| FR-31 consent before collection | ● | ● | ● | | | | | |
| FR-32 pause / resume | ● | | | | | | | |
| FR-33 delete all data | ● | ● | ● | ● | ● | ● | | ● |
| FR-34 withdraw consent | ● | ● | | ● | | | | |
| FR-36 export own data | | | ● | ● | ● | | | |
| FR-38 device pairing (proposed) | ● | | ● | ● | | | | |
| FR-44 outside hours: active minutes only (proposed) | ● | | | | | | | |
| NFR-01 no typed text | ● | ● | | | | | | |
| NFR-02 no screens, titles, URLs | ● | | | | | | | |
| NFR-03 aggregates only, schema | ● | | | ● | | | | |
| NFR-06 CPU ≤ 2 % | ● | | | | | | | |
| NFR-07 RAM ≤ 100 MB | ● | | | | | | | |
| NFR-08 batch visible in 60 s | | | ● | ● | ● | | ● | ● |
| NFR-09 restart in 30 s | ● | | | | | | | |
| NFR-11 TLS 1.2+ | ● | | ● | ● | | | | |
| NFR-12 JWT, role checks | | | | ● | | | | |
| NFR-13 password hashes | | | | ● | | | | ● |
| NFR-14 2 clicks from tray | ● | | | | | | | |
| NFR-15 ≤ 2 alerts per day | | | | | ● | | | |
| NFR-16 reason for every alert | ● | | ● | | | | ● | |
| NFR-17 deterministic scoring | | | | | | | ● | |
| NFR-18 no medical words | ● | | ● | | | | ● | |
| NFR-19 evaluation vs rule-based | | | | | | | ● | |
| NFR-21 Windows and macOS | ● | | | | | | | |
| NFR-23 docker compose up | | | | | | | | ● |
| NFR-24 GDPR Art. 5 principles | ● | ● | ● | ● | ● | | | ● |
| NFR-25 Kazakhstan personal data law | ● | ● | ● | ● | ● | | | ● |

## 10. Open points

- D3 (where the baseline is computed) needs the supervisor's decision.
- FR-38–FR-47 are to be added to BURN-9 and the Overleaf requirements document.
- Calendar and communication integrations stay out of the prototype. They are shown in the context diagram as optional.
