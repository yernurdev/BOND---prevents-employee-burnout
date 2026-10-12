# Project Proposal
## BOND
### An Intelligent Service for Preventing Professional Burnout and Optimizing Employee Workload Based on Analysis of Computer Work Patterns

**Diploma Project**  
**Astana IT University**  
**October 2026**

---

### 1. Project Title

**BOND: An Intelligent Service for Preventing Professional Burnout and Optimizing Employee Workload Based on Indirect Analysis of Computer Activity Patterns**

---

### 2. Team Members

* **Baktiyar Kuanysh**, Backend, Systems and AI Engineer (Go, Python, ML). Responsible for the backend microservice architecture, the telemetry ingestion pipelines, the baseline and anomaly calculation logic, the machine learning service, the database schema, the service contracts and the verification plan.
* **Yernur Syrlibayev**, Frontend, Desktop UI and Product Engineer (React, TypeScript). Responsible for product definition and user research, requirements, UX design and prototype, the web dashboard with its data visualization, the Python desktop telemetry agent with its system tray interface (pause and data deletion), state management, API integration and the UI design system.

Both team members take part in the user interviews, supervisor meetings and code reviews.

---

### 3. Supervisor

**Nursultan Khaimuldin Gazizovich**, Senior Lecturer, Astana IT University.

---

### 4. Problem Statement

The WHO includes burn-out in the ICD-11 as an occupational phenomenon resulting from chronic workplace stress that has not been successfully managed. Burnout is associated with lower productivity and motivation and with higher staff turnover [1, 2]. Three problems make it hard to detect and prevent in knowledge-work teams today:

1. **Diagnostics arrive late and depend on opinion.** HR surveys and one-on-one meetings happen rarely and carry subjective bias, so fatigue is often reported only after performance has already dropped.
2. **Existing monitoring tools are intrusive or do not address fatigue.** Employee-monitoring products such as Time Doctor, ActivTrak and Hubstaff offer screenshots and activity tracking, which can reduce employee trust and raise privacy concerns under regulations such as the GDPR and the Law of the Republic of Kazakhstan on Personal Data and its Protection. Time-analytics tools such as RescueTime and Microsoft Viva Insights focus on time use and collaboration patterns rather than on individual cognitive fatigue estimated from interaction dynamics. The systems comparison will check these claims feature by feature.
3. **Task allocation ignores fatigue.** Task trackers such as Jira and Linear plan work by priority and estimates, not by how a person’s cognitive capacity changes during the day, so demanding tasks can land in the hours when a person is most tired.

Research on keystroke and mouse dynamics suggests that passive interaction signals carry information about stress and emotional state [3, 4]. We have not found an accessible tool that combines privacy-preserving fatigue indication from such signals with workload planning; the systems comparison will test this. BOND addresses this gap as a client-server system that estimates deviations of a person’s cognitive state from their own baseline using passive telemetry (keystroke dynamics, cursor movement and window switching frequency) and uses the result to balance workload.

---

### 5. Target Users

| Role | Access Level | Description |
| :--- | :--- | :--- |
| **Employee** | Private access to personal metrics | Sees personal fatigue trends, baseline deviation (Z-score), break reminders and work-rest balance statistics. Management cannot see this data. |
| **Team Lead / Manager** | Aggregated and anonymized team overview | Sees team-level capacity and risk indicators for balancing sprint workloads. Has no access to individual raw metrics, personal timelines or activity logs. |
| **HR / Administrator** | High-level organizational metrics | Monitors department-level burnout risk trends and retention indicators. |

The target organizations are IT companies and remote or hybrid teams doing computer-intensive knowledge work.

---

### 6. Aim

To build a working prototype of a privacy-first system that indicates early signs of cognitive fatigue from passive interaction telemetry (digital phenotyping), measured against each person’s own behavioral baseline, and that uses this information to distribute workload better and to protect the employee’s state of deep focus.

---

### 7. Objectives

1. Formulate the problem and the requirements, including non-functional requirements for data protection (GDPR and the personal data law of Kazakhstan) and for a lightweight background agent.
2. Review the literature of the last five years on machine learning for stress detection, behavioral biometrics and digital phenotyping, together with foundational work on burnout (Maslach).
3. Compare RescueTime, Microsoft Viva Insights, Time Doctor, ActivTrak and Hubstaff on fatigue estimation and privacy, using one consistent set of criteria.
4. Design a microservice architecture with an API gateway, a telemetry service, a task service and an ML service. External clients use REST/JSON, and internal services use gRPC with Protocol Buffers.
5. Develop a desktop telemetry agent for macOS and Windows (Linux if time permits). It collects key dwell time, flight time between keystrokes, error rate (backspace usage), mouse trajectory curvature and velocity, and active window switching frequency. It has a system tray interface and lets the user pause collection and delete their history.
6. Build privacy into the design. The agent takes no screenshots, captures no typed text and does not inspect window contents. It processes raw input events locally and sends only aggregated statistical features to the server in 5-minute batches.
7. Implement the Go backend: an API gateway with JWT authentication, role-based access control and WebSockets, plus telemetry ingestion that calculates individual baselines and Z-scores. Services use PostgreSQL with a separate schema each and process batches asynchronously through NATS JetStream.
8. Develop the ML service (Python, FastAPI, gRPC) for baseline normalization and anomaly detection that indicates deviation consistent with cognitive fatigue or deep focus, starting from a statistical Z-score baseline and adding ML models (scikit-learn, LightGBM) step by step, with experiments in Jupyter Notebooks.
9. Implement a task-reordering service that places demanding tasks in high-focus intervals and routine work in lower-energy intervals. Jira and Linear are replaced by a mock client.
10. Develop a React and TypeScript web dashboard with an employee view and an aggregated, anonymized manager view.
11. Package the system with Docker Compose, set up CI/CD, and evaluate detection quality, latency and agent resource use on synthetic and volunteer data against a simple rule-based baseline detector. Write the documentation.

---

### 8. Expected Outcomes

The project should deliver a working prototype that runs with Docker Compose and consists of the desktop agent, the backend microservices, the ML service and the web dashboard:
* The system indicates patterns consistent with cognitive fatigue from input telemetry alone, without manual check-in surveys during normal use. Detection quality is assessed against a reference collected from volunteers (for example optional self-reports) and compared with a rule-based baseline.
* It makes no screen captures, keeps no text logs and does not inspect window contents. Telemetry is reduced to statistical features such as means, variances and Z-scores.
* Baseline normalization adapts to each person’s usual working pattern.
* Task-reordering recommendations match demanding work to focus intervals.
* The documentation set includes a literature review, a comparison of existing systems, a technology comparison, a requirements specification, architecture diagrams with the `.proto` contracts, a verification and evaluation plan and a final report.

Quality targets (for example precision, recall, alert rate, latency and agent CPU and memory limits) will be fixed in the requirements specification and the verification plan.

---

### 9. Project Scope

#### In Scope
* A desktop telemetry agent that aggregates raw input events locally.
* The backend microservices (gateway, telemetry, tasks) and the ML service.
* The baseline calculation and Z-score anomaly pipeline.
* Role-based web dashboards: an employee view and an aggregated manager view.
* A task-reordering service with a Jira and Linear mock client.
* Evaluation on synthetic and volunteer data.

#### Out of Scope
* Medical diagnosis of burnout or any clinical claim. The system reports fatigue and risk indicators only.
* Screenshots, screen or webcam recording, keylogging and reading messages.
* Production integrations with real Jira or Linear accounts and corporate systems such as HRIS and Slack.
* Mobile applications and production-scale deployment.

#### Engineering Complexity
The project combines a cross-platform desktop agent that processes signals on the device, an event-driven Go microservice backend (gRPC, NATS JetStream, PostgreSQL), a Python ML service that models each user separately, and a role-based web application. The privacy requirements also constrain the architecture, since raw input data must never leave the device.

---

### 10. Planned Technology Stack

This is the current plan. The technology comparison will weigh each major choice against its alternatives.

| Component | Technologies |
| :--- | :--- |
| **Desktop agent** | Python 3.11+, pynput, pystray, httpx, PyInstaller |
| **Web dashboard** | React 18, TypeScript, Vite, Zustand, TanStack Query, Recharts, Ant Design, CSS Modules |
| **Backend** | Go (Gin, pgx), JWT, RBAC, WebSockets |
| **ML service** | Python, FastAPI, gRPC, scikit-learn, LightGBM, Jupyter |
| **Communication** | REST/JSON (external), gRPC with Protocol Buffers (internal), NATS JetStream |
| **Data and deployment** | PostgreSQL (separate schemas per service), Docker Compose |

---

### 11. Risks and Mitigations

| Risk | Mitigation |
| :--- | :--- |
| **No real labeled fatigue or burnout data** | Use a personal-baseline approach, synthetic data generators and volunteer data (with optional self-reports) for evaluation. |
| **Privacy concerns and user distrust** | Collect metadata only, aggregate raw input locally, ask for explicit consent, anonymize manager views and let users pause collection and delete data. |
| **Cross-platform input hooking and agent overhead** | Prototype on the target platforms early and measure CPU and memory use during evaluation. |
| **ML complexity** | Start from statistical Z-score baselines, add ML models step by step and keep them explainable. |

---

### References

* **[1]** World Health Organization. *International Classification of Diseases, 11th Revision (ICD-11)*, QD85 Burn-out. No DOI is assigned. Available at: https://icd.who.int/
* **[2]** C. Maslach and M. P. Leiter. *Understanding the burnout experience: recent research and its implications for psychiatry.* World Psychiatry, 15(2), 2016. DOI: [10.1002/wps.20311](https://doi.org/10.1002/wps.20311)
* **[3]** C. Epp, M. Lippold and R. L. Mandryk. *Identifying emotional states using keystroke dynamics.* In Proc. ACM CHI, 2011, pp. 715–724. DOI: [10.1145/1978942.1979046](https://doi.org/10.1145/1978942.1979046)
* **[4]** L. M. Vizer, L. Zhou and A. Sears. *Automated stress detection using keystroke and linguistic features: an exploratory study.* Int. J. Human-Computer Studies, 67(10), 2009, pp. 870–886. DOI: [10.1016/j.ijhcs.2009.07.005](https://doi.org/10.1016/j.ijhcs.2009.07.005)
