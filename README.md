# BOND — Burnout Prevention & Workload Optimization System

BOND is a client-server system designed to detect cognitive fatigue and optimize workload distribution using passive computer interaction telemetry (keystroke dynamics, cursor movement, window switching frequency).

The system relies on statistical anomaly detection (Z-scores) relative to an individual behavioral baseline, without recording screen content or capturing typed text (Privacy-by-Design).

---

## 1. Description

Traditional time trackers log activity by recording screens, taking webcam snapshots, or logging keystrokes. BOND uses **digital phenotyping**: evaluating *how* a person interacts with input devices rather than *what* they are doing.

A background agent collects low-level interaction metrics:
* Key dwell time (duration a key is depressed)
* Flight time (intervals between consecutive keystrokes)
* Error rate / backspace usage frequency
* Mouse trajectory curvature and velocity
* Active window switching frequency

The backend processes aggregated telemetry batches, tracks individual baselines, and flags anomalies indicating cognitive exhaustion.

---

## 2. Problem Statement

1. **Delayed and Subjective Diagnostics:** Standard HR surveys and 1-on-1 meetings occur infrequently and suffer from subjective bias; employees often report fatigue only after performance drops or burnout occurs.
2. **Intrusive Surveillance Tools:** Existing commercial solutions (Time Doctor, ActivTrak, Hubstaff) offer screenshots and activity tracking. This can reduce employee trust and raises privacy questions under the GDPR and the personal data law of Kazakhstan.
3. **Static Task Allocation:** Task trackers (Jira, Linear) do not account for cognitive capacity fluctuations during the workday, often routing demanding tasks during peak fatigue.

---

## 3. Target Users

| Role | Access Level | Description |
| :--- | :--- | :--- |
| **Employee** | Private access to personal metrics | Views personal fatigue trends, baseline deviation (Z-score), break reminders, and work-rest balance statistics. Individual data is not exposed to management. |
| **Team Lead / Manager** | Aggregated & anonymized team overview | Views team-level capacity metrics and risk indicators to balance sprint workloads. No access to individual raw metrics, personal timelines, or activity logs. |
| **HR / Administrator** | High-level organizational metrics | Monitors department-level burnout risk trends and retention indicators. |

---

## 4. Expected Outcomes

* **Passive Fatigue Detection:** Identification of cognitive fatigue patterns from input telemetry without requiring manual user input or check-in surveys.
* **Privacy Guarantees:** Zero screen captures, zero text logging, and zero inspection of window contents. Telemetry is aggregated into statistical features (means, variances, Z-scores).
* **Adaptive Task Prioritization:** Task reordering recommendations that align demanding tasks with high-focus intervals and routine work with lower-energy intervals.
* **Objective Baseline Calibration:** Unsupervised baseline normalization adapted to each individual's normal working patterns.

---

## 5. Team & Responsibilities

* **Baktiyar Kuanysh** — *Backend, Systems & AI Engineer*
  * Backend service (Golang)
  * Telemetry ingestion pipelines and core calculation logic (Golang)
  * Machine learning models and baseline anomaly detection (Python, LightGBM)
  * PostgreSQL schema design and service contracts

* **Yernur Syrlibayev** — *Frontend, Desktop UI & Product Engineer*
  * Web dashboard and data visualization (React, TypeScript, Vite)
  * Desktop telemetry agent and system tray service (Python, PyInstaller)
  * State management, API integration, and UI design system (Ant Design, Zustand, Recharts)

---

## 6. Supervisor

* **Academic / Project Supervisor:** Nursultan Khaimuldin Gazizovich

---

## 7. Scope & Status

* **Course:** Capstone Project (CP 2026). Weekly plan: [docs/project-management.md](docs/project-management.md)
* **Done:** analysis and design documents, batch schema with Go and Python tests, proof of concept of the fatigue signal ([src/ml](src/ml/README.md)), and the MVP: consent → typing → backend → employee screen ([demo](#demo))
* **Next (week 5):** personal baseline, daily level with reasons, tray menu, installer
* **Later:** release with login, deletion and trends (week 6), tests and pilot (weeks 7–8), final package (weeks 9–10)
* **Prior work:** the documents dated October 2026 were written before the course started

| Document | |
| :--- | :--- |
| Requirements and backlog | [BOND_Requirements.md](docs/BOND_Requirements.md), [backlog.md](docs/backlog.md) |
| Architecture and decisions | [architecture.md](docs/architecture.md), [adr/](docs/adr/README.md), [diagrams/](diagrams/) |
| Privacy and standards | [privacy-data-flow.md](docs/privacy-data-flow.md), [standards-check.md](docs/standards-check.md) |
| Plan and risks | [project-management.md](docs/project-management.md) |
| Verification | [Verification_Plan.md](docs/Verification_Plan.md) |
| Supervisor feedback, AI use | [supervisor-feedback.md](docs/supervisor-feedback.md), [ai-log.md](docs/ai-log.md) |

---

## 8. Technologies

### Desktop Agent
* **Language & Runtime:** Python 3.11+
* **Input Hooking:** `pynput` (keystroke flight/dwell timing, mouse trajectory)
* **System Tray:** `pystray`
* **Transport:** `httpx` (asynchronous REST batch delivery)
* **Packaging:** PyInstaller

### Frontend Dashboard
* **Framework:** React 18, TypeScript, Vite
* **State Management:** Zustand, TanStack Query
* **Visualizations:** Recharts
* **UI Components & Styling:** Ant Design, CSS Modules

### Backend (one Go service in the MVP, see docs/adr/ADR-004-one-go-service.md)
* **API Gateway:** Go (Gin), JWT authentication, RBAC, WebSockets
* **Telemetry Service:** Go (`pgx`), baseline tracking, Z-score computation
* **Task Service:** Go, task reordering engine, Jira/Linear mock client

### ML Service
* **Framework:** Python, FastAPI, gRPC
* **Algorithms:** Z-score rules; Isolation Forest for comparison (scikit-learn)
* **Environment:** Jupyter Notebooks (training/experiments)

### Infrastructure & Communication
* **External API:** REST / JSON (Agent → Gateway, Web Dashboard → Gateway)
* **Internal Communication:** REST / JSON between the backend and the ML Service (gRPC and NATS JetStream are in the October target, not in the MVP)
* **Database:** PostgreSQL (separate schemas per service)
* **Deployment:** Docker Compose

---

## 9. Links

* **Issue Tracker (YouTrack):** [YouTrack Project Board](https://yakarta.youtrack.cloud/agiles/177-26/current)
* **Project Proposal:** [docs/ProjectProposal.md](docs/ProjectProposal.md)
* **Project Specifications:** [preventiion-employee-burnout.md](preventiion-employee-burnout.md)
* **Documentation:** [docs/](docs/)
* **Architecture Diagrams:** [diagrams/](diagrams/)
* **UX-Prototype(pre-defence-1):** [Vercel-deployed-prototype](https://bond-ui-prototype.vercel.app/)
* **Figma:** [Figma](https://www.figma.com/design/rMMjStoaMq3Bik46O1pry9/Untitled?node-id=1-2&t=ptVnYGmd7yEodpY1-1)

---

### Risk register, dependencies and milestones

**Project management plan:** [docs/project-management.md](docs/project-management.md) — risks, dependencies, milestones and next tasks.

**Issue Tracker (YouTrack,Sprint 002):** [YouTrack Project Board for 002 sprint](https://yakarta.youtrack.cloud/agiles/177-26/180-295)

---

## 10. Setup, Run & Test

### Prerequisites
* Docker & Docker Compose (v2.0+)
* Go (1.21+)
* Python (3.11+)
* Node.js (20+) for the dashboard
* `make` (on Windows: Git Bash or WSL)

### Repository structure

| Folder | What goes there |
| :--- | :--- |
| `src/agent` | Desktop agent (Python) |
| `src/dashboard` | Web dashboard (React) |
| `src/backend` | Go backend: one service (ADR-004) |
| `src/ml` | ML Service (Python) |
| `proto` | gRPC contracts |
| `config` | Settings template |
| `tests` | Tests that use more than one component |
| `docs`, `diagrams` | Documentation and diagrams |

Owners and rules are in [src/README.md](src/README.md).

### First start

```bash
cp config/.env.example .env
docker compose up -d --build --wait   # or: make up
curl http://localhost:8080/healthz    # {"status":"ok"}
```

The dashboard is at http://localhost:5173. This starts PostgreSQL, the Go backend and the dashboard; the backend runs the database migrations and adds the test accounts ([src/backend/README.md](src/backend/README.md)). If port 5432 is busy, change `POSTGRES_PORT` in `.env`. With another `GATEWAY_PORT` also change `VITE_API_BASE_URL` and `AGENT_GATEWAY_URL`; with another `DASHBOARD_PORT` also change `CORS_ALLOWED_ORIGINS`.

### Demo

```bash
make setup PYTHON=python3.12   # once, any Python 3.11+
make demo
```

`make demo` starts everything and sends generated work days of six people (about a month for the main account) through the real code of the agent: events → 5-minute windows → local queue → backend. It checks the numbers of the backend and prints the accounts for the dashboard. Days that are already in the database are skipped. Nothing is recorded from your keyboard or mouse. To start again from an empty database: `docker compose down -v`.

To see your own data instead, run the agent: [src/agent/README.md](src/agent/README.md#run).

### Commands

| Command | What it does |
| :--- | :--- |
| `make setup` | Installs Python and dashboard dependencies (Python packages go to `.venv`) |
| `make up` / `make down` | Starts / stops all services in Docker |
| `make demo` | Starts everything and sends generated test days from the agent to the dashboard |
| `make test` | Runs the tests of every module |
| `make lint` | Runs the linters of every module |
| `make proto` | Generates Go and Python code from `proto/` |

The same checks run on GitHub for every pull request ([ci.yml](.github/workflows/ci.yml)): Go with PostgreSQL, Python on Linux, Windows and macOS, the dashboard, and `make demo` with the restart test. Merge only when they are green.

If `python3` is older than 3.11, choose another one: `make setup PYTHON=python3.12`. A module is included in `make test` and `make lint` as soon as it has a `go.mod`, `pyproject.toml` or `package.json`. `make up` needs `docker-compose.yml`, `make proto` needs [buf](https://buf.build) and the `.proto` files.
