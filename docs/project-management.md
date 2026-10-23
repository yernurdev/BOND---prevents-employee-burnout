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
| R3 | **OS API limits.** On macOS, keyboard capture with pynput needs Accessibility permission and pystray cannot show notifications; on Windows, events from other processes may be missed. | High | Medium | Test capture on macOS and Windows early in BURN-17. Clear permission step in onboarding. Alerts on macOS through a small Tkinter window and the dashboard. Linux stays optional. | YS |
| R4 | **ML accuracy too low.** Published field results for keyboard and mouse stress detection are weak. | High | Medium | Goal is relative: beat the rule-based baseline, not a fixed accuracy. Rules and Z-scores first; LightGBM only if it is better. Report results honestly with limits. | BK |
| R5 | **Scope too big** for two people and the time left. | High | High | MoSCoW priorities in the requirements; Must items first. Real Jira/Linear, mobile, Linux and production deployment are out of scope. Features from the UI design (FR-38–FR-47) are Should or Could unless the supervisor says otherwise. | Both |
| R6 | **Time conflicts with studies** (exams, other courses). | Medium | Medium | Plan in one-week steps with buffer before each milestone. Tasks are small enough to finish in a week. Each member can take over the other's simple tasks. | Both |
| R7 | **Supervisor or users not available.** Feedback may come late; volunteers may not join the pilot. | Medium | Medium | Ask for feedback through the pull requests and a fixed meeting slot. Interviewees P1–P3 already agreed to be contacted; recruit pilot volunteers early. Record decisions in YouTrack so work can continue. | YS |
| R8 | **Agent too heavy.** Python with PyInstaller may break the 100 MB memory limit. | Medium | Medium | Measure CPU and memory as soon as the first agent build runs (BURN-24). If the limit is broken: lighter libraries, longer aggregation step, or move work out of the agent. | YS |
| R9 | **Integration problems** between Go and Python services. | Medium | Medium | Agree `.proto` contracts first (BURN-15) and keep them in `/proto`. Contract tests in CI. Integrate early with stubs. | BK |
| R10 | **Open design decisions** (where the baseline is computed; after-hours tracking; showing names in support requests) block work. | Medium | Low | Default choices are written in `docs/architecture.md`; work continues with them. Confirm with the supervisor in BURN-27. | Both |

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
  B15[BURN-15 proto contracts] --> B16[BURN-16 Docker Compose]
  B15 --> B19[BURN-19 API Gateway]
  B16 --> B19
  B19 --> B20[BURN-20 Telemetry Service]
  B17[BURN-17 Agent capture] --> B18[BURN-18 Agent tray and upload]
  B19 --> B18
  B18 --> B24[BURN-24 Agent overhead]
  B21[BURN-21 Synthetic data and baseline] --> B22[BURN-22 ML Service skeleton]
  B20 --> B22
  B23[BURN-23 Dashboard MVP] --> B25[BURN-25 Integration]
  B18 --> B25
  B22 --> B25
  B27[BURN-27 Supervisor decisions] --> B26[BURN-26 Requirements update]
```

The critical path is **contracts → Docker Compose → gateway → telemetry → integration**. A delay there moves Pre-defense 2.

## 5. Next steps after 24 October

The work for Pre-defense 2 is split into two parts:

- **Sprint 002 (25 Oct – 25 Nov 2026):** the foundation that the rest depends on. These tasks have fixed deadlines.
- **Backlog for Pre-defense 2:** the remaining tasks. They are planned into the next sprints when the Pre-defense 2 date is known; until then their deadline is Pre-defense 2.

Each task is created in YouTrack with the owner, expected result, acceptance criteria and deadline below.

### 5.1 Sprint 002 (25 Oct – 25 Nov 2026)

| Task | Owner | Expected result | Acceptance criteria | Deadline | Depends on |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [BURN-15](https://yakarta.youtrack.cloud/issue/BURN-15) Define `.proto` contracts | BK | `proto/` with telemetry, task and ML services; generated Go and Python code | Builds in CI; every RPC in `docs/architecture.md` exists | 31 Oct | — |
| [BURN-16](https://yakarta.youtrack.cloud/issue/BURN-16) Docker Compose and CI | BK | PostgreSQL, NATS and service skeletons start with one command; CI runs lint and tests | `docker compose up` → all healthy in < 5 min (NFR-23) | 7 Nov | BURN-15 |
| [BURN-17](https://yakarta.youtrack.cloud/issue/BURN-17) Agent: input capture and aggregation | YS | pynput capture, key class reduction, 5-minute feature windows, unit tests | Unit tests for FR-01–FR-10 pass on macOS and Windows | 14 Nov | — |
| [BURN-19](https://yakarta.youtrack.cloud/issue/BURN-19) API Gateway | BK | Gin service: JWT, roles, batch endpoint with schema check, `/me` endpoints | 401/403 tests pass; invalid batches rejected (NFR-03, NFR-12) | 21 Nov | BURN-15, BURN-16 |
| [BURN-21](https://yakarta.youtrack.cloud/issue/BURN-21) Synthetic data and rule-based baseline | BK | Generator with labelled episodes; baseline detector from the verification plan | Same seed gives the same data; baseline runs on it | 25 Nov | — |
| [BURN-23](https://yakarta.youtrack.cloud/issue/BURN-23) Dashboard MVP | YS | Onboarding, Dashboard, Trend and Privacy pages on a mock API | Pages match the Figma prototype; component tests pass | 25 Nov | — |
| [BURN-26](https://yakarta.youtrack.cloud/issue/BURN-26) Update requirements | YS | FR-38–FR-47 from the UI design added to the requirements document, with priorities | Requirements, architecture and use cases use the same IDs | 14 Nov | BURN-27 |
| [BURN-27](https://yakarta.youtrack.cloud/issue/BURN-27) Supervisor feedback and decisions | Both | Pre-defense 1 feedback recorded; open decisions confirmed | Each comment has an answer or a linked change | 7 Nov | Feedback received |

### 5.2 Backlog for Pre-defense 2

| Task | Owner | Expected result | Acceptance criteria | Deadline | Depends on |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [BURN-18](https://yakarta.youtrack.cloud/issue/BURN-18) Agent: tray, consent, pause, delete, upload | YS | pystray menu, local SQLite outbox, httpx upload, pause and delete | Nothing collected before consent; pause stops capture; batch accepted by the gateway | Pre-defense 2 | BURN-17, BURN-19 |
| [BURN-20](https://yakarta.youtrack.cloud/issue/BURN-20) Telemetry Service | BK | NATS consumer, storage, baseline, Z-scores, team aggregates with k ≥ 5 | Unit tests for FR-11, FR-12, FR-22 pass | Pre-defense 2 | BURN-19 |
| [BURN-22](https://yakarta.youtrack.cloud/issue/BURN-22) ML Service skeleton | BK | FastAPI + gRPC `ScoreDay` with rules and reasons | Same input gives the same result; each result has 1–3 reasons (NFR-16, NFR-17) | Pre-defense 2 | BURN-20, BURN-21 |
| [BURN-24](https://yakarta.youtrack.cloud/issue/BURN-24) Agent overhead measurement | YS | 8-hour CPU and memory log on macOS and Windows | Results recorded; CPU ≤ 2 %, memory ≤ 100 MB or an action plan | Pre-defense 2 | BURN-18 |
| [BURN-25](https://yakarta.youtrack.cloud/issue/BURN-25) First integration and demo | Both | Agent → gateway → telemetry → ML → dashboard on one machine | One synthetic day shows a level and reasons on the dashboard (IT-1) | Pre-defense 2 | BURN-18, BURN-22, BURN-23 |
| [BURN-28](https://yakarta.youtrack.cloud/issue/BURN-28) Interviews with a team lead and HR | YS | 1–2 more interviews with the same guide | Notes and findings updated | Pre-defense 2 | — |

Task IDs BURN-15–BURN-28 are reserved for these items; the links work once the tasks are created in YouTrack.

After Pre-defense 2 the plan continues with: Task Service and team view, privacy checks PR-1–PR-9, pilot with volunteers, usability test, full evaluation and the final report. These tasks are added after the Pre-defense 2 feedback.
