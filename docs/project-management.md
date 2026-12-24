# BOND: Project Management

This document lists the project risks, the dependencies between tasks and components, the milestones, and the next tasks after Pre-defense 1 (24 October 2026).

- YouTrack project: [BURN board](https://yakarta.youtrack.cloud/agiles/177-26/current)
- Repository: [github.com/yernurdev/BOND---prevents-employee-burnout](https://github.com/yernurdev/BOND---prevents-employee-burnout)

## 1. Team and way of working

| Member | Area | Owns |
| :--- | :--- | :--- |
| Baktiyar Kuanysh (BK) | Backend, systems and ML | Go services, `.proto` contracts, NATS, PostgreSQL, ML service, evaluation |
| Yernur Syrlibayev (YS) | Frontend, desktop agent and product | Desktop agent, web dashboard, UX, user research, requirements |

- Every work item is a YouTrack task `BURN-n` with an owner, expected result, acceptance criteria and deadline.
- Branch per task: `research/BURN-n-short-name` or `feature/BURN-n-short-name`. Commit messages start with `BURN-n:`.
- Changes reach `main` only through a pull request that references the task and says how the work was checked.
- Each submitted stage gets a Git tag: `pre-defense-1` (with `prob-period-1`), `pre-defense-2`, `final-pre-defense`. Tags are not moved after submission.
- Short team sync once a week; supervisor feedback is recorded in the related pull request or task.

## 2. Milestones

| Milestone | Date | What must be ready | Tag |
| :--- | :--- | :--- | :--- |
| **Pre-defense 1** | 24 Oct 2026 | Analysis, design and planning: proposal, literature review, existing-systems and technology comparisons, interviews, requirements, architecture and diagrams, use cases, UX prototype, verification plan, this plan | `pre-defense-1`, `prob-period-1` |
| **Pre-defense 2** | Date set by the department | Working prototype: desktop agent (capture, aggregation, tray, pause, delete), backend (gateway, telemetry with baseline and Z-scores) and dashboard prototype, running with Docker Compose; first overhead measurements | `pre-defense-2` |
| **Final pre-defense** | Date set by the department | Integrated system: ML service, task suggestions, team view, privacy checks passed; evaluation on synthetic and pilot data against the rule-based baseline; usability test | `final-pre-defense` |
| **Final defense** | Date set by the department | Final report, presentation and demo; all documents updated to the final version | — |

The dates of the later milestones are not published yet. When they are, the backlog in Section 5.2 is split into sprints so that every task ends at least one week before its milestone.

## 3. Risk register

Probability and impact: Low / Medium / High.

| ID | Risk | Probability | Impact | Mitigation | Owner |
| :--- | :--- | :--- | :--- | :--- | :--- |
| R1 | **No real labelled burnout or fatigue data.** No public dataset matches our signals and target. | High | High | Personal baseline and Z-scores need no labels. Synthetic data with known episodes for the main evaluation. SWELL-KW as a public check. Small pilot with optional check-ins as the reference. Claims limited to "indicators". | BK |
| R2 | **Privacy and legal concerns.** Users or the committee may see BOND as monitoring; the Kazakhstan personal data law is not yet analysed article by article. | Medium | High | Privacy by design: only aggregates leave the computer, no text or screens, groups of 5+ for managers, consent, pause and delete. Privacy checks PR-1–PR-9 before each release. Legal analysis of Law No. 94-V before the final pre-defense. | YS |
| R3 | **OS API limits.** On macOS, keyboard capture with pynput needs the Input Monitoring permission and pystray cannot show notifications; on Windows, events from other processes may be missed. | High | Medium | Test capture on macOS and Windows early (BURN-30). Clear permission step in onboarding. Alerts on macOS through a small Tkinter window and the dashboard. Linux stays optional. | YS |
| R4 | **ML accuracy too low.** Published field results for keyboard and mouse stress detection are weak. | High | Medium | Goal is relative: beat the rule-based baseline, not a fixed accuracy. Rules and Z-scores first; LightGBM only if it is better. Report results honestly with limits. | BK |
| R5 | **Scope too big** for two people and the time left. | High | High | MoSCoW priorities in the requirements; Must items first. Real Jira/Linear, mobile, Linux and production deployment are out of scope. Features from the UI design (FR-38–FR-47) are Should or Could unless the supervisor says otherwise. | Both |
| R6 | **Time conflicts with studies** (exams, other courses). | Medium | Medium | Plan in one-week steps with buffer before each milestone. Tasks are small enough to finish in a week. Each member can take over the other's simple tasks. | Both |
| R7 | **Supervisor or users not available.** Feedback may come late; volunteers may not join the pilot. | Medium | Medium | Ask for feedback through the pull requests and a fixed meeting slot. Interviewees P1–P3 already agreed to be contacted; recruit pilot volunteers early. Record decisions in YouTrack so work can continue. | YS |
| R8 | **Agent too heavy.** Python with PyInstaller may break the 100 MB memory limit. | Medium | Medium | Measure CPU and memory as soon as the first agent build runs (BURN-35). If the limit is broken: lighter libraries, longer aggregation step, or move work out of the agent. | YS |
| R9 | **Integration problems** between Go and Python services. | Medium | Medium | Agree `.proto` contracts first (BURN-20) and keep them in `/proto`. Contract tests in CI. Integrate early with stubs. | BK |
| R10 | **Open design decisions** (where the baseline is computed; after-hours tracking; showing names in support requests) block work. | Medium | Low | Default choices are written in `docs/architecture.md`; work continues with them. Confirm them with the supervisor. | Both |

## 4. Dependencies

### 4.1 Between components

| Component | Depends on | Why |
| :--- | :--- | :--- |
| Desktop agent upload | Batch schema and gateway endpoint | The agent must send exactly the agreed fields |
| Telemetry Service | `.proto` contracts, NATS, PostgreSQL schema, batch schema | Reads batches from NATS and serves data to the gateway over gRPC |
| ML Service | Daily feature format from Telemetry, synthetic data | Its input is the daily features; rules are tuned on synthetic data |
| Task Service | Focus intervals from Telemetry, mock tracker | Places demanding tasks in the user's own focus hours |
| Web dashboard | REST API contract of the gateway | Pages show what the API returns; a mock API is used until the gateway is ready |
| Team view | Team aggregates with the group-of-5 rule | No team data can be shown before this rule works |
| Evaluation | Working pipeline, synthetic data, rule-based baseline | All metrics compare BOND with the baseline on the same data |

### 4.2 Between tasks

```mermaid
flowchart LR
  B18["BURN-18 Repo structure"] --> B20["BURN-20 gRPC contracts"]
  B17["BURN-17 Fix the config"] --> B21["BURN-21 Docker Compose"]
  B18 --> B21
  B21 --> B22["BURN-22 Database tables"]
  B21 --> B23["BURN-23 API Gateway skeleton"]
  B22 --> B24["BURN-24 Login and roles"]
  B23 --> B24
  B19["BURN-19 Batch format (JSON Schema)"] --> B25["BURN-25 Receive batches"]
  B24 --> B25
  B22 --> B26["BURN-26 Save data in Telemetry"]
  B25 --> B26
  B20 --> B27["BURN-27 Daily summary endpoint"]
  B24 --> B27
  B26 --> B27
  B18 --> B28["BURN-28 CI pipeline"]
  B18 --> B29["BURN-29 Agent skeleton"]
  B29 --> B30["BURN-30 Keyboard and mouse capture"]
  B30 --> B31["BURN-31 5-minute features"]
  B31 --> B32["BURN-32 Window switch counter"]
  B19 --> B33["BURN-33 Local storage and sending"]
  B25 --> B33
  B31 --> B33
  B30 --> B34["BURN-34 Consent check"]
  B32 --> B35["BURN-35 Agent resource test"]
  B33 --> B35
  B34 --> B35
  B18 --> B36["BURN-36 Dashboard skeleton"]
  B24 --> B37["BURN-37 Dashboard login"]
  B36 --> B37
  B27 --> B38["BURN-38 Employee screen v0"]
  B37 --> B38
  B28 --> B39["BURN-39 End-to-end demo"]
  B33 --> B39
  B34 --> B39
  B38 --> B39
  B26 --> B40["BURN-40 Baseline and Z-score"]
  B19 --> B41["BURN-41 Test data generator"]
```

The critical path is **Docker Compose → gateway → login → receiving batches → telemetry → daily summary → employee screen → end-to-end demo**. A delay there moves the sprint result.

## 5. Next steps after 24 October

The work for Pre-defense 2 is split into two parts:

- **Sprint 002 (14–27 Dec 2026):** the first working path from the agent to the dashboard. The deadline of all its tasks is the end of the sprint.
- **Backlog for Pre-defense 2:** the remaining work. It is planned into the next sprints when the Pre-defense 2 date is known; until then its deadline is Pre-defense 2.

The current status of each task is on the [BURN board](https://yakarta.youtrack.cloud/agiles/177-26/current). Supervisor feedback on Pre-defense 1 was collected in [BURN-15](https://yakarta.youtrack.cloud/issue/BURN-15); the final repository check and tagging were done in [BURN-16](https://yakarta.youtrack.cloud/issue/BURN-16).

### 5.1 Sprint 002 (14–27 Dec 2026)

| Task | Owner | Expected result | Acceptance criteria | Depends on |
| :--- | :--- | :--- | :--- | :--- |
| [BURN-17](https://yakarta.youtrack.cloud/issue/BURN-17) Fix the config | BK | One name for each NATS subject, DB schema and URL in the config and the docs; JWT lives 15 minutes | Config and docs match | — |
| [BURN-18](https://yakarta.youtrack.cloud/issue/BURN-18) Repo structure | YS | One folder per component, `Makefile` with `up`, `test`, `proto`, `lint` | Everyone knows where their code goes | — |
| [BURN-19](https://yakarta.youtrack.cloud/issue/BURN-19) Batch format (JSON Schema) | BK | JSON Schema of the batch with valid and invalid examples; unknown fields are rejected | Go and Python accept and reject the same examples | — |
| [BURN-20](https://yakarta.youtrack.cloud/issue/BURN-20) gRPC contracts | BK | `.proto` files for telemetry, ML and task services, code generation; only `GetSummary` is implemented in this sprint | `make proto` generates Go and Python code | BURN-18 |
| [BURN-21](https://yakarta.youtrack.cloud/issue/BURN-21) Docker Compose | BK | PostgreSQL and NATS with health checks; DB schemas are created automatically | `docker compose up` gives all services healthy | BURN-17, BURN-18 |
| [BURN-22](https://yakarta.youtrack.cloud/issue/BURN-22) Database tables | BK | Migrations for users, teams, devices and 5-minute windows; unique `batch_id`; test users | Migrations run on a clean database | BURN-21 |
| [BURN-23](https://yakarta.youtrack.cloud/issue/BURN-23) API Gateway skeleton | BK | Gin server with config from env, logs, `/healthz` and Dockerfile | Gateway runs in Compose, `/healthz` returns 200 | BURN-21 |
| [BURN-24](https://yakarta.youtrack.cloud/issue/BURN-24) Login and roles | BK | Login, 15-minute JWT and refresh token, bcrypt password hashes, role check on every endpoint | No token gives 401, wrong role gives 403 (NFR-12, NFR-13) | BURN-22, BURN-23 |
| [BURN-25](https://yakarta.youtrack.cloud/issue/BURN-25) Receive batches | BK | `POST /api/v1/batches` checks the batch against the schema and sends it to NATS | Valid gives 202, invalid 400, duplicate gives one message (NFR-03, NFR-10) | BURN-19, BURN-24 |
| [BURN-26](https://yakarta.youtrack.cloud/issue/BURN-26) Save data in Telemetry | BK | Telemetry Service reads batches from NATS and saves the windows without duplicates | Restart test passes, no data is lost | BURN-22, BURN-25 |
| [BURN-27](https://yakarta.youtrack.cloud/issue/BURN-27) Daily summary endpoint | BK | `GET /api/v1/me/summary` with active minutes, number of windows and *calibrating* status; user ID only from the token | Dashboard can get today's numbers | BURN-20, BURN-24, BURN-26 |
| [BURN-28](https://yakarta.youtrack.cloud/issue/BURN-28) CI pipeline | BK | Tests and linters for Go, Python and React on every pull request; no merge into `main` without green CI | Every pull request shows its CI status | BURN-18 |
| [BURN-29](https://yakarta.youtrack.cloud/issue/BURN-29) Agent skeleton | YS | Python 3.11 project with ruff, pytest and settings from env; logs never contain typed text | Agent starts and tests run | BURN-18 |
| [BURN-30](https://yakarta.youtrack.cloud/issue/BURN-30) Keyboard and mouse capture | YS | pynput capture that keeps only the key class and timing; replay mode for tests | Typing `secret-123` leaves no trace of it (FR-01) | BURN-29 |
| [BURN-31](https://yakarta.youtrack.cloud/issue/BURN-31) 5-minute features | YS | Typing speed, dwell and flight time, correction rate, mouse speed and direction changes; raw events are deleted after each window | Scripted tests match the expected values (FR-02–FR-04, FR-09, FR-10) | BURN-30 |
| [BURN-32](https://yakarta.youtrack.cloud/issue/BURN-32) Window switch counter | YS | Number of active-window changes on Windows and macOS, without app names, titles or URLs | 12 switches in a test give 12 in the batch (FR-05) | BURN-31 |
| [BURN-33](https://yakarta.youtrack.cloud/issue/BURN-33) Local storage and sending | YS | SQLite queue of unsent batches, kept up to 7 days and sent with retries | No lost or duplicate batches after going offline (NFR-10) | BURN-19, BURN-25, BURN-31 |
| [BURN-34](https://yakarta.youtrack.cloud/issue/BURN-34) Consent check | YS | Agent does not listen to keyboard or mouse before consent; consent is set with a command for now | No events and no batches before consent (FR-31) | BURN-30 |
| [BURN-35](https://yakarta.youtrack.cloud/issue/BURN-35) Agent resource test | YS | CPU and memory of the agent measured for 1 hour on Windows and macOS | We know if the agent fits CPU ≤ 2 % and memory ≤ 100 MB (NFR-06, NFR-07) | BURN-32, BURN-33, BURN-34 |
| [BURN-36](https://yakarta.youtrack.cloud/issue/BURN-36) Dashboard skeleton | YS | React, Vite and TypeScript app with Ant Design, Zustand, TanStack Query and pages by role | App builds and runs | BURN-18 |
| [BURN-37](https://yakarta.youtrack.cloud/issue/BURN-37) Dashboard login | YS | Login page, token storage and automatic refresh; protected pages redirect to login | User can log in and stay logged in | BURN-24, BURN-36 |
| [BURN-38](https://yakarta.youtrack.cloud/issue/BURN-38) Employee screen v0 | YS | Today's active minutes, windows and *calibrating* status, without medical words | Screen shows real data from the API | BURN-27, BURN-37 |
| [BURN-39](https://yakarta.youtrack.cloud/issue/BURN-39) End-to-end demo | YS | `make demo` starts everything and runs a test day: agent → server → dashboard; also runs in CI | Data from the agent appears on the dashboard | BURN-28, BURN-33, BURN-34, BURN-38 |
| [BURN-40](https://yakarta.youtrack.cloud/issue/BURN-40) Baseline and Z-score (if time) | BK | Personal norm from the first 5 days and a Z-score for each window | Unit tests pass, for example norm 200 ± 20 ms and window 240 ms give Z = 2.0 | BURN-26 |
| [BURN-41](https://yakarta.youtrack.cloud/issue/BURN-41) Test data generator (if time) | YS | Script that creates fake users and days in the batch format | Generated batches pass the schema | BURN-19 |

BURN-40 and BURN-41 are done only if there is time left. Otherwise they move to the next sprint.

### 5.2 Backlog for Pre-defense 2

These items have no YouTrack task yet. Each one gets its `BURN-n` number when it is planned into a sprint.

| Item | Owner | Expected result | Acceptance criteria | Depends on |
| :--- | :--- | :--- | :--- | :--- |
| Agent: tray, consent screen, pause, delete | YS | pystray menu, consent screen instead of the command, pause and delete | Pause stops capture; deleted data is gone from the computer and the server | BURN-33, BURN-34 |
| Agent: remaining signals | YS | App categories, sessions and breaks, after-hours minutes | Unit tests for FR-06, FR-07, FR-08 pass on macOS and Windows | BURN-32 |
| Telemetry: team aggregates | BK | Aggregates only for groups with k ≥ 5 | Unit tests for FR-21, FR-22 pass | BURN-26 |
| Labelled episodes and rule-based baseline | BK | Fatigue episodes in the test data; baseline detector from the verification plan | Same seed gives the same data; baseline runs on it | BURN-41 |
| ML Service skeleton | BK | FastAPI + gRPC `ScoreDay` with rules and reasons | Same input gives the same result; each result has 1–3 reasons (NFR-16, NFR-17) | BURN-20, BURN-40 |
| Dashboard: Onboarding, Trend and Privacy pages | YS | The remaining employee pages | Pages match the Figma prototype; component tests pass | BURN-38 |
| Agent overhead, full measurement | YS | 8-hour CPU and memory log on macOS and Windows | CPU ≤ 2 %, memory ≤ 100 MB or an action plan | BURN-35 |
| Integration with ML | Both | Agent → gateway → telemetry → ML → dashboard on one machine | One synthetic day shows a level and reasons on the dashboard (IT-1) | BURN-39, ML Service skeleton |
| Update requirements | YS | FR-38–FR-47 from the UI design added to the requirements document, with priorities | Requirements, architecture and use cases use the same IDs | — |
| Interviews with a team lead and HR | YS | 1–2 more interviews with the same guide | Notes and findings updated | — |

After Pre-defense 2 the plan continues with: Task Service and team view, privacy checks PR-1–PR-9, pilot with volunteers, usability test, full evaluation and the final report. These tasks are added after the Pre-defense 2 feedback.
