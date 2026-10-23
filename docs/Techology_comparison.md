Technology Comparison 

BOND: An Intelligent Service for Preventing Professional Burnout and Optimizing Employee Workload Based on Analysis of Computer Work Patterns 

October 2026 

1\. Purpose, inputs and scope 

This document justifies the key technology decisions of BOND against the project requirements. The requirements used here are the objectives of the project proposal (O1–O11) and its risk table. The formal requirement identifiers will be added after the requirements specification (BURN-9) is written; the column “BURN-9 IDs” in Section 4 is reserved for them. 

Requirements from the proposal that drive the decisions: 

• O1: non-functional requirements for data protection (GDPR and the personal data law of Kazakhstan) and for a lightweight background agent. 

• O4: microservice architecture with an API gateway, telemetry service, task service and ML service; REST/JSON for external clients and gRPC with Protocol Buffers internally. 

• O5, O6: desktop agent for macOS and Windows (Linux if time permits) with a system tray interface, pause and deletion of history; raw input processed locally and only aggre gated features sent in 5-minute batches. 

• O7: Go backend with JWT authentication, role-based access control, WebSockets, base lines and Z-scores, PostgreSQL with a separate schema per service, asynchronous pro cessing through NATS JetStream. 

• O8: ML service in Python (FastAPI, gRPC), starting from a statistical Z-score baseline and adding ML models step by step. 

• O10: React and TypeScript web dashboard. 

• O11: evaluation against a simple rule-based baseline; risks in the proposal: no labelled fatigue data, privacy concerns, cross-platform input hooking and agent overhead, ML complexity. 

2\. Decision records 

2.1. D1. Desktop telemetry agent: language and runtime 

Context. The agent captures keyboard and mouse events on the user’s computer, aggregates them locally, shows a tray icon with pause and delete controls, and sends features in 5-minute 

1  
batches (O5, O6). It must be lightweight (O1) and run on macOS and Windows, with Linux if time permits. 

Alternatives. (A) Python with pynput, pystray and PyInstaller, as in the proposal; (B) Go with a third-party input hook library; (C) Node.js with a native hook module, running as the main process of an Electron app. 

Evidence. 

• pynput: on macOS, recent versions restrict keyboard monitoring, so the process needs root or an application whitelisted under accessibility (assistive devices) access, while mouse monitoring is not affected; on Linux an X server with \$DISPLAY must be run ning, and under Wayland only applications running under Xwayland deliver events (lim ited functionality); on Windows, virtual events sent by other processes may not be re ceived \[T1\]. 

• pystray: on Windows all features are available; on macOS run() must be called from the main thread and notifications are not supported; on Linux the appindicator backend is preferred, the gtk backend may not show an icon on gnome-shell without a third-party plugin, and the xorg fallback supports no menu except a default action \[T2\]. 

• PyInstaller bundles an application and its dependencies, including the Python interpreter, into one package; it is not a cross-compiler, so the bundle for each OS must be built on that OS; it is tested on Windows, macOS and Linux \[T3\]. 

• Go: the gohook package is a global event hook based on libuiohook; its page does not state the supported operating systems or whether cgo is needed, and the module is not marked stable (not v1) \[T4\]. 

• Node.js: the iohook package is a native global keyboard and mouse listener; its page does not list macOS, ties versions to Node and Electron versions and does not state whether the project is maintained \[T5\]. Electron embeds Chromium and Node.js in each applica tion \[T17\]. 

• Research on keyboard and mouse dynamics uses features close to those of the agent, such as dwell time and backspace count (Pepa et al., 2021), but this does not favour a language. 

• Footprint of each option under BOND’s workload has not been measured. Criteria and scores. 

2

Criterion Weight Python (pynput, pystray, 

PyInstaller)   
Go (third-party input hook)   
Node.js / 

Electron main process 

Global keyboard and mouse capture on target OS 

Resource footprint (lightweight agent)   
25 4 2 2 20 2\* 4\* 1\* 

Team skills and effort 20 4\* 3\* 4\* Packaging per OS 15 3 4\* 3\* System tray support 10 4 2\* 3\* 

Code reuse with feature and ML code   
10 5 2\* 2\* 

Weighted total (max 500\) 100 355 290 245 Draft scores 1–5 (5 \= best). \* \= judgement without a measurement or a source read; to be confirmed. 

Decision. Keep Python (A), as in the proposal. It has documented hooks for all three operating systems, a documented tray library, one packaging tool for each OS and the same language as the ML service. The alternatives lose mainly on input-hook maturity and documentation (B, C). 

Consequences and risks. 

• macOS requires the user to grant accessibility permission; the onboarding must explain it \[T1\]. The tray loop must own the main thread on macOS \[T2\]. 

• Linux support depends on X11 or Xwayland, which is consistent with the proposal word ing “Linux if time permits” \[T1\],\[T2\]. 

• Three separate build machines or CI runners are needed, because PyInstaller does not cross-compile \[T3\]. 

• The decision is conditional on a benchmark: if the CPU and memory limits set in BURN 9 are not met, Go (B) is the fallback to re-evaluate. 

To check. Measure CPU and memory of a pynput-based collector at the proposed aggregation rate on Windows and macOS; read the requirements of gohook (cgo, supported OS) if the fallback is needed. 

2.2. D2. Backend services: language 

Context. The backend contains an API gateway with JWT, RBAC and WebSockets, a telemetry service that computes individual baselines and Z-scores, and a task service (O4, O7). The ML service is separate (Python, gRPC), so the backend does not run model code (O8). 

Alternatives. (A) Go with Gin and pgx, as in the proposal; (B) Node.js with Fastify; (C) Python with FastAPI. 

Evidence. 

3  
• Go structures concurrent software with goroutines and channels and follows the principle “share memory by communicating” \[T7\]. 

• FastAPI runs def path operations in an external threadpool and recommends async def when libraries support await; for CPU-bound work such as machine learning the docu mentation points to multiprocessing \[T6\]. 

• Fastify describes itself as a framework with low overhead and a plugin architecture and ships TypeScript types; its performance figures are the vendor’s illustrative benchmark \[T8\]. 

• The gRPC documentation lists Go, Python and Node.js among its supported languages \[T9\]. Criteria and scores. 

Criterion Weight Go (Gin, pgx) Node.js (Fastify) Python (FastAPI) 

Concurrency model for batch ingestion and WebSockets gRPC support (internal con tracts)   
30 4\* 3\* 3\* 20 5 4 4\* 

Team skills 35 4\* 3\* 3\* 

Language reuse with agent and ML code   
15 2\* 2\* 5\* 

Weighted total (max 500\) 100 390 305 350 Draft scores 1–5 (5 \= best). \* \= judgement without a measurement or a source read; to be confirmed. 

Decision. Keep Go (A). The decisive points are the team’s Go skills (Baktiyar’s role) and the documented concurrency model for many small batch requests and WebSocket connections, with gRPC support. Because ML runs in a separate Python service, the loss of language reuse is small. 

Consequences and risks. Two languages are maintained in the backend side (Go and Python), so the contracts between them must be defined in .proto files first. Alternative (C) remains a simpler option if the Go services prove too costly to build within the schedule. 

To check. Choose and compare the JWT, RBAC and WebSocket libraries in Go when BURN-9 fixes the security requirements; no library was evaluated for this document. 

2.3. D3. Data storage 

Context. Each service has its own schema; the stored data are aggregated feature batches, baselines, scores and tasks, with role-based access (O7). The agent also keeps local history that the user can delete (O5). 

Alternatives. (A) PostgreSQL with a schema per service, as in the proposal; (B) SQLite; (C) TimescaleDB on PostgreSQL; (D) ClickHouse. 

4  
Evidence. 

• PostgreSQL: a database contains one or more named schemas; by default users cannot access objects in schemas they do not own, and access is granted with the USAGE privi lege; schemas are not strictly isolated, because a connected user can reach objects of any schema in the database if the privileges allow it \[T11\]. 

• SQLite is appropriate for embedded and local storage and as a file format for desktop applications; with many clients accessing one database over a network a client/server engine should be considered; it locks the whole database file for writes; a need for fine grained access control suggests another engine \[T12\]. 

• Timescale hypertables are PostgreSQL tables with special features for time-series data, and anything possible with regular PostgreSQL tables is possible with them \[T13\]. 

• ClickHouse is a column-oriented SQL database for online analytical processing of very large datasets; the page notes that this layout makes restoring single rows harder \[T14\]. 

• *Volume estimate (illustration, not a project figure).* One feature row per user per 5-minute batch gives 12 rows per hour. With an assumed 100 users working 8 hours a day this is 100 *×* 12 *×* 8 \= 9 600 rows per day, about 2.4 million rows for 250 working days. The assumed number of users and rows is not in the proposal and must be replaced by the figures of BURN-9. 

Criteria and scores.   
Criterion Weight PostgreSQL (schema per 

service)   
SQLite TimescaleDB (on 

PostgreSQL)   
ClickHouse 

Separation of service data and access control 

Many clients writing over a network 

Fit for BOND data volume and time-series queries   
30 5 2 5 3\* 25 5 1 5 4\* 20 4 4 5 5 

Operational simplicity 15 4\* 5\* 3\* 2\* Local control of data 10 3\* 5\* 3\* 3\* 

Weighted total (max 500\) 100 445 290 450 350 Draft scores 1–5 (5 \= best). \* \= judgement without a measurement or a source read; to be confirmed. 

Decision. Keep PostgreSQL with a schema per service (A). TimescaleDB (C) scores 5 points higher in the draft totals, a difference within the uncertainty of the starred scores, and it adds an extension to install and operate; at the estimated volume plain PostgreSQL is enough, so the extension is deferred. PostgreSQL supports many clients over a network, per-schema privileges and the expected small volume. TimescaleDB stays the upgrade path because hypertables are 

5  
PostgreSQL tables, so the move would not change the query language. SQLite is rejected for the shared server store, ClickHouse as unnecessary for the estimated volume. 

Consequences and risks. Separate schemas are a namespace and privilege boundary inside one database, not a separate database per service \[T11\]; the privileges of each service role must be set explicitly. Open question for the team: the agent’s local history store is not specified in the proposal. SQLite is a documented fit for local desktop data \[T12\] and is the candidate; the decision is not taken here. 

To check. Replace the volume illustration with the real team size and retention period; decide the local store of the agent. 

2.4. D4. ML approach 

Context. The ML service must indicate deviations consistent with fatigue from per-user fea tures, starting from a Z-score baseline and adding ML step by step (O8). There is no labelled fatigue or burnout dataset (risk table), and the evaluation compares against a rule-based baseline (O11). 

Alternatives. (A) statistical Z-score baseline, which is also the rule-based baseline; (B) clas sical ML, either Isolation Forest (unsupervised) or LightGBM (supervised gradient boosting); (C) sequence models (LSTM, transformer). 

Evidence. 

• Isolation Forest isolates observations with random splits, anomalies get shorter paths, and fit ignores the labels (y is not used) \[T15\]. 

• LightGBM is a gradient boosting framework using tree-based learning, with faster train ing, lower memory use and parallel and GPU learning as stated advantages \[T16\]. As supervised models, gradient boosting models need labels. 

• In the simulated-office study of Naegelin et al. gradient boosting on mouse and keyboard features performed best, and SHAP plots explained the models (2023). In their 8-week field study with 36 employees the one-fits-all model reached a Spearman correlation of 0.078, personalised models averaged 0.188, and the authors state that deep learning was limited by the small data volume (2025, preprint). 

• Pepa et al. used Random Forest with Multiple Instance Learning on 62 volunteers (2021). Criteria and scores. 

6

Criterion Weight Z-score baseline 

(statistical, 

rule-based) 

Isolation 

Forest (unsu pervised)   
LightGBM (supervised gradient 

boosting)   
Sequence models 

(LSTM, 

transformer) 

No labelled data needed 25 5 5 1 2\* 

Works with small data and per-user baselines   
25 4\* 3\* 3 1 

Explainability 20 5 3\* 4 2\* 

Evidence in the reviewed lit erature 

Implementation and training effort   
15 3\* 2\* 5 2 15 5 4\* 3\* 2\* 

Weighted total (max 500\) 100 445 350 300 175 Draft scores 1–5 (5 \= best). \* \= judgement without a measurement or a source read; to be confirmed. 

Decision (proposed, for the team to confirm). Stage the approach as the proposal already plans: (1) Z-score baseline per user as the first detector and as the rule-based baseline for the evaluation; (2) Isolation Forest as the first ML addition, because it needs no labels; (3) LightGBM only if volunteers provide enough labels (for example optional self-reports), which answers the open question about what LightGBM is trained on; (4) sequence models are not part of the prototype. The totals favour the Z-score baseline on the current evidence because of the missing labels and small data, not because ML is considered unsuitable. 

Consequences and risks. Detection quality will be moderate according to the literature (Sec tion 4 of BURN-5), so alerts must be worded as indicators. Isolation Forest has not appeared in the reviewed stress-detection studies, so the choice has no direct literature support yet. 

To check. Compare the Z-score baseline, Isolation Forest and (if labels exist) LightGBM on synthetic and volunteer data using the metrics of the verification plan. 

2.5. D5. Dashboard delivery 

Context. The proposal specifies a React and TypeScript web dashboard with employee and manager views (O10) and a tray interface inside the agent (O5). With Tauri dropped, the ques tion is whether the interface needs a separate desktop application. 

Alternatives. (A) Web dashboard served by the backend, plus the agent’s tray; (B) Electron desktop application wrapping the same React code. 

Evidence. Electron is a framework for desktop applications in JavaScript, HTML and CSS that embeds Chromium and Node.js into the binary and runs on Windows, macOS and Linux \[T17\]. The proposal puts the pause and delete controls in the agent’s tray, so the dashboard needs no access to input events. 

Criteria and scores. 

7

Criterion Weight Web dashboard served by the 

backend   
Electron desktop app 

Reuse of the React and Type Script dashboard 

Access without installation (employee, manager, HR) Packaging and update effort across OS   
30 5 5 25 5 2 20 5 2\* 

Native desktop capabilities 10 2 4\* 

Footprint 15 5\* 2\* 

Weighted total (max 500\) 100 470 310 

Draft scores 1–5 (5 \= best). \* \= judgement without a measurement or a source read; to be confirmed. 

Decision. Web dashboard (A) plus the tray interface of the agent. It reuses the React code, needs no installation for managers and HR and avoids a second packaged application. 

Consequences and risks. Features that need the desktop (notifications to the employee) must come from the agent; pystray does not support notifications on macOS or on the Linux xorg backend \[T2\], so a notification design is still open. 

2.6. D6. Communication between components 

Context. External clients use REST/JSON, internal services use gRPC with Protocol Buffers, and batches are processed asynchronously through NATS JetStream (O4, O7). The agent sends a batch every 5 minutes (O6). 

Alternatives. (A) REST/JSON everywhere; (B) gRPC between services only; (C) gRPC plus NATS JetStream for batch ingestion, as in the proposal. 

Evidence. gRPC lists Go, Python and Node.js among the supported languages with mini mum versions Go 1.13+ and Python 3.10+ \[T9\]. In NATS JetStream a consumer can de liver messages on request (pull consumer) with explicit acknowledgement after processing, and MaxAckPending limits the number of unacknowledged messages (default 1000\) \[T10\]. The page opened does not describe formal delivery guarantees, so none is assumed. 

Criteria and scores. 

8  
Criterion Weight REST/JSON everywhere   
gRPC between services only   
gRPC plus 

NATS JetStream for batches 

Language support for Go and Python services   
25 4\* 5 5 

Explicit, typed contracts 20 2\* 4\* 4\* 

Buffering and decoupling of 5-minute batches   
30 1\* 2\* 5 

Simplicity (moving parts) 25 5\* 4\* 2\* Weighted total (max 500\) 100 295 365 405 Draft scores 1–5 (5 \= best). \* \= judgement without a measurement or a source read; to be confirmed. 

Decision. Keep (C) as in the proposal: gRPC contracts for service-to-service calls (Go and Python are both supported) and JetStream for the batch ingestion path, so that the telemetry service can acknowledge a batch only after processing it. The cost is one more component to run in Docker Compose. 

To check. Read the JetStream delivery and acknowledgement documentation to confirm the redelivery behaviour needed for idempotent batch processing. 

3\. Summary of decisions 

ID Decision Choice Main reason and condition 

D1 Agent language and runtime   
Python (pynput, pystray, PyInstaller)   
Documented hooks and tray on target OS, same language as ML; conditional on a CPU and memory benchmark 

D2 Backend language Go (Gin, pgx) Team skills and concurrency model; ML sep arate, so language reuse matters less 

D3 Server storage PostgreSQL, schema per service 

D4 ML approach Staged: Z-score, then Isolation Forest, then 

LightGBM if labels 

exist 

D5 Dashboard delivery Web dashboard plus agent tray 

D6 Communication gRPC plus NATS JetStream 

9  
Network clients, per-schema privileges, small volume; TimescaleDB as upgrade path No labels and small data; sequence models excluded from the prototype 

Reuse of React code, no installation Typed contracts and buffered batch ingestion   
4\. Traceability to requirements 

DecisionProposal requirements BURN-9 IDs Notes 

D1 O1, O5, O6, risk “cross-platform input 

hooking and agent 

overhead”   
to be added after BURN-9   
CPU and memory limits not yet defined 

D2 O4, O7 to be added after BURN-9 

D3 O5, O7 to be added after BURN-9   
Security requirements for JWT and RBAC pending 

Real data volume and retention pending 

D4 O8, O11, risks “no labelled data” and “ML 

complexity”   
to be added after BURN-9   
Metric targets in the verification plan 

D5 O5, O10 to be added after BURN-9 

D6 O4, O6, O7 to be added after BURN-9 

5\. Open items   
Notification design open 

• Replace draft scores marked \* by measurements or by source-based evidence; at mini mum run the agent benchmark (D1). 

• Link every decision to the requirement IDs of BURN-9. 

• Not read in this review: documentation of the Go and Node.js hook libraries beyond the package pages, JetStream delivery guarantees, and the TimescaleDB product pages beyond the hypertable description. 

• Decide the local storage of the agent (D3) and the notification mechanism (D5). 

References 

\[T1\] pynput documentation, “Platform limitations”. https\://pynput.readthedocs.io/en/ latest/limitations.html. Accessed 22 Oct 2026\. 

\[T2\] pystray documentation, “Creating a system tray icon”. https\://pystray.readthedocs.io/en/ latest/usage.html. Accessed 22 Oct 2026\. 

\[T3\] PyInstaller documentation (v6.14.2), manual index. https\://pyinstaller.org/en/v6.14.2/ \_sources/index.rst.txt. Accessed 22 Oct 2026\. 

10  
\[T4\] robotn/gohook, Go package page. https\://pkg.go.dev/github.com/robotn/gohook. Ac cessed 22 Oct 2026\. 

\[T5\] iohook, npm package page. https\://www\.npmjs.com/package/iohook. Accessed 22 Oct 2026\. 

\[T6\] FastAPI documentation, “Concurrency and async / await”. https\://fastapi.tiangolo.com/ async/. Accessed 22 Oct 2026\. 

\[T7\] The Go Blog, “Share Memory By Communicating”. https\://go.dev/blog/codelab-share. Accessed 22 Oct 2026\. 

\[T8\] Fastify, project website. https\://www\.fastify.dev. Accessed 22 Oct 2026\. \[T9\] gRPC documentation. https\://grpc.io/docs/. Accessed 22 Oct 2026\. 

\[T10\] NATS documentation, “JetStream consumers”. https\://docs.nats.io/nats-concepts/ jetstream/consumers. Accessed 22 Oct 2026\. 

\[T11\] PostgreSQL documentation (version 17), “Schemas” (mirror). https\://access.crunchydata. com/documentation/postgresql17/17.1/ddl-schemas.html. Accessed 22 Oct 2026\. 

\[T12\] SQLite, “Appropriate Uses For SQLite” (source text of the documentation page). https\://www\. sqlite.org/src/artifact/fc46eae081251c3c. Accessed 22 Oct 2026\. 

\[T13\] Timescale documentation, “Hypertables”. https\://docs.timescale.com/ using-timescaledb/hypertables. Accessed 22 Oct 2026\. 

\[T14\] ClickHouse documentation, “Introduction”. https\://clickhouse.com/docs/intro. Ac cessed 22 Oct 2026\. 

\[T15\] scikit-learn documentation, sklearn.ensemble.IsolationForest. https\:// scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest. Accessed 22 Oct 2026\. 

\[T16\] LightGBM, project README. https\://cdn.jsdelivr.net/gh/microsoft/LightGBM@ master/README.md. Accessed 22 Oct 2026\. 

\[T17\] Electron documentation, “What is Electron?”. https\://electronjs.org/docs/latest. Ac cessed 22 Oct 2026\. 

\[P1\] L. Pepa et al. Stress detection in computer users from keyboard and mouse dynamics. *IEEE Trans actions on Consumer Electronics*, 67(1):12–19, 2021\. https\://doi.org/10.1109/TCE.2020. 3045228 

\[P2\] M. Naegelin et al. An interpretable machine learning approach to multimodal stress detection in a simulated office environment. *Journal of Biomedical Informatics*, 139:104299, 2023\. https: //doi.org/10.1016/j.jbi.2023.104299 

\[P3\] M. Naegelin et al. One does not fit all: Detecting work-related stress from mouse, keyboard, and cardiac data in the field. Preprint, medRxiv, 2025, not peer reviewed. https\://doi.org/10. 1101/2025.08.02.25332538 

11  
\[P4\] BOND project proposal, Astana IT University, October 2026\. 12