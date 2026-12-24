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
2. **Intrusive Surveillance Tools:** Existing commercial solutions (Time Doctor, ActivTrak, Hubstaff) rely on invasive methods (screen captures, keyloggers, activity percentage trackers). This damages employee trust and violates privacy regulations (GDPR).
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
  * Microservices architecture (Golang)
  * Telemetry ingestion pipelines and core calculation logic (Golang)
  * Machine learning models and baseline anomaly detection (Python, LightGBM)
  * NATS JetStream event streaming, PostgreSQL schema design, and gRPC contracts

* **Yernur Syrlibayev** — *Frontend, Desktop UI & Product Engineer*
  * Web dashboard and data visualization (React, TypeScript, Vite)
  * Desktop telemetry agent and system tray service (Python, PyInstaller)
  * State management, API integration, and UI design system (Ant Design, Zustand, Recharts)

---

## 6. Supervisor

* **Academic / Project Supervisor:** Nursultan Khaimuldin Gazizovich

---

## 7. Scope & Status

* **Current Stage:** Pre-defense 1 (Diploma Project)
* **Milestones:**
  * [x] Problem formulation and project proposal ([docs/ProjectProposal.md](docs/ProjectProposal.md))
  * [x] Monorepo structure, environment configurations, and CI/CD baseline
  * [x] Literature review and analysis table ([docs/literature-review.md](docs/literature-review.md))
  * [x] Existing systems and technology comparisons ([docs/existing-systems-comparison.md](docs/existing-systems-comparison.md), [docs/Techology_comparison.md](docs/Techology_comparison.md))
  * [x] User interviews ([docs/interview_full.md](docs/interview_full.md))
  * [x] Requirements specification with acceptance criteria ([docs/BOND_Requirements.md](docs/BOND_Requirements.md))
  * [x] Architecture and diagrams ([docs/architecture.md](docs/architecture.md), [diagrams/](diagrams/))
  * [x] Use cases and UX prototype ([docs/Use-cases.md](docs/Use-cases.md), [prototype](https://bond-ui-prototype.vercel.app/))
  * [x] Verification and evaluation plan ([docs/Verification_Plan.md](docs/Verification_Plan.md))
  * [x] Risk register, dependencies and milestones ([docs/project-management.md](docs/project-management.md))
  * [ ] Protobuf definitions (`.proto`) and gRPC microservice scaffolding
  * [ ] Desktop telemetry agent prototype (macOS / Windows)
  * [ ] Baseline calculation and Z-score anomaly pipeline
  * [ ] Web dashboard MVP (employee view & aggregated manager view)
  * [ ] Task reordering service integration (Jira / Linear mock)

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

### Backend (Golang Microservices)
* **API Gateway:** Go (Gin), JWT authentication, RBAC, WebSockets
* **Telemetry Service:** Go (`pgx`), baseline tracking, Z-score computation
* **Task Service:** Go, task reordering engine, Jira/Linear mock client

### ML Service
* **Framework:** Python, FastAPI, gRPC
* **Algorithms:** scikit-learn, LightGBM (unsupervised anomaly detection)
* **Environment:** Jupyter Notebooks (training/experiments)

### Infrastructure & Communication
* **External API:** REST / JSON (Agent → Gateway, Web Dashboard → Gateway)
* **Internal Communication:** gRPC + Protocol Buffers (`.proto`)
* **Message Broker:** NATS JetStream (asynchronous processing of 5-minute telemetry batches)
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
| `src/backend/gateway`, `src/backend/telemetry`, `src/backend/task` | Go services |
| `src/ml` | ML Service (Python) |
| `proto` | gRPC contracts |
| `config` | Settings template |
| `tests` | Tests that use more than one component |
| `docs`, `diagrams` | Documentation and diagrams |

Owners and rules are in [src/README.md](src/README.md).

### Commands

| Command | What it does |
| :--- | :--- |
| `make setup` | Installs Python and dashboard dependencies (Python packages go to `.venv`) |
| `make up` / `make down` | Starts / stops all services in Docker |
| `make test` | Runs the tests of every module |
| `make lint` | Runs the linters of every module |
| `make proto` | Generates Go and Python code from `proto/` |

If `python3` is older than 3.11, choose another one: `make setup PYTHON=python3.12`. A module is included in `make test` and `make lint` as soon as it has a `go.mod`, `pyproject.toml` or `package.json`. `make up` needs `docker-compose.yml`, `make proto` needs [buf](https://buf.build) and the `.proto` files.
