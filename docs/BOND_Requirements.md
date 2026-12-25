# BOND: Requirements Specification

Diploma project, Astana IT University. Baktiyar Kuanysh, Yernur Syrlibayev. Supervisor: Nursultan Khaimuldin Gazizovich.

Version for PA2, December 2026. This file replaces the October version; `BOND_Requirements.pdf` is the old October copy.

**Changes since October**
- FR-38 to FR-47 moved here from `architecture.md`, with acceptance criteria.
- FR-38 is Should instead of Must: until pairing exists, the user signs in to the agent. *To be confirmed by the supervisor.*
- FR-14 has measurable limits. FR-16 no longer calls the data sent from local-only mode anonymous (`privacy-data-flow.md`).
- NFR-25 is split into four checks. NFR-26 and NFR-27 are proposed.
- Use case numbers are now the same as in `Use-cases.md`.

## 1. Purpose and scope

BOND estimates signs of cognitive fatigue from how a person uses the computer, never from what they do, and compares each person only with their own baseline. It reports indicators, not a medical diagnosis [1, 2].

Out of scope: medical diagnosis, screenshots, screen or webcam recording, keylogging, reading messages, real Jira/Linear/HRIS/Slack integrations, mobile apps, production-scale deployment, and any view of one person for managers or HR.

## 2. Sources of the requirements

SUP: project proposal and supervisor brief. [n]: reference list. ES: `existing-systems-comparison.md`. UI: interface prototype. INT-n: interview findings below.

| Code | Finding | Interviews |
|---|---|---|
| INT-1 | Tiredness is noticed late, by feeling. Nobody tracks it. | P1–P4 |
| INT-2 | First signs are re-reading, small mistakes and slow simple tasks. | P1, P2, P3 |
| INT-3 | Energy peaks at different times for different people. | P1–P4 |
| INT-4 | Much work has little input: reading, calls, teaching. | P1, P2, P4 |
| INT-5 | Screenshots and being judged feel like control. | P1, P2, P4 |
| INT-6 | Data should stay on the device; a company server is a reason to refuse. | P1, P2/P3, P4 |
| INT-7 | Managers, HR and outside companies must not see personal data. | P1, P2/P3, P4 |
| INT-8 | Pause and full deletion without asking anyone. | P1, P4 |
| INT-9 | Use must be voluntary. | P1, P2/P3, P4 |
| INT-10 | Advice must be quiet and must not interrupt calls, classes or focus. | P1, P2/P3, P4 |
| INT-11 | People stop if advice is wrong, the computer slows down or data use is unclear. | P1, P2/P3, P4 |
| INT-12 | Small anonymous groups can reveal a person (assumption). | P1 |
| INT-13 | Task hints are followed only after they prove right (assumption). | P2/P3 |
| INT-14 | A plain explanation matters more than open source code. | P1, P4 |

## 3. Roles

| Role | Can see | Cannot see |
|---|---|---|
| Employee | All of their own data, indicators, alerts and task suggestions | Anyone else's data |
| Team lead / Manager | Team totals for groups of 5 or more active users | Any one person's data |
| HR / Administrator | Department and organisation trends for groups of 5 or more; support requests that an employee sent (FR-41) | Any other data of one person |

Priorities follow MoSCoW: Must (needed for the prototype), Should (planned), Could (if time allows). Test codes are explained in `Verification_Plan.md`; UA, UT, UG, UM and UK are unit tests of the agent, telemetry, gateway, ML and task parts, CT contract tests, PoC tests in `src/ml/tests`, EV the evaluation, IN an inspection of a document.

## 4. Functional requirements

### Signal collection (desktop agent)

| ID | Requirement | Priority | Source | Tests |
|---|---|---|---|---|
| FR-01 | The agent records the time of each key press and release. Each key is stored only as correction (Backspace, Delete) or other. Key codes and typed characters are never stored. | Must | SUP; [3, 4, 5]; INT-2 | UA, PR-1 |
| FR-02 | The agent measures input intensity for each 5-minute window: keystrokes per minute, mouse events per minute and active minutes. | Must | SUP | UA |
| FR-03 | The agent computes typing features for each window: mean and variance of dwell time and flight time, and the correction rate. | Must | SUP; [3, 4, 5, 7]; INT-2 | UA |
| FR-04 | The agent computes mouse speed and the number of direction changes for each window. | Should | SUP; [9, 4, 5] | UA |
| FR-05 | The agent counts switches between active windows in each window. | Must | SUP; indirect evidence [11] | UA |
| FR-06 | The agent finds the category of the active application on the device (Development, Communication, Documents, Browser, Meetings, Other) from the process name. Only the time per category is stored or sent; process names, window titles and URLs never are. The user can edit the mapping, exclude applications or turn this signal off. | Should | SUP; INT-6 | UA, PR-2 |
| FR-07 | The agent detects work sessions and breaks. A break is at least 5 minutes without input. Each day it records the number and length of sessions and breaks. | Must | SUP; INT-10 | UA |
| FR-08 | The agent measures after-hours work: active minutes outside the working hours and days set by the user. | Must | SUP; ES [16]; INT notes P1, P4 | UA |
| FR-09 | Every 5 minutes the agent turns raw events into aggregated features and removes the raw events. Only the aggregated batch is kept or sent. | Must | SUP; [13]; INT-6 | UA, PR-3 |
| FR-10 | A window with less than 30 active seconds is marked insufficient data and is not used for scoring. | Must | [8]; INT-4 | UA, PoC |

### Processing and risk scoring

| ID | Requirement | Priority | Source | Tests |
|---|---|---|---|---|
| FR-11 | The system builds a personal baseline (mean and standard deviation of each feature) from the user's first 5 working days. After that, it updates the baseline over the last 4 weeks. | Must | SUP; [6, 7, 8]; INT-3 | UT, PoC |
| FR-12 | For each window the system computes a Z-score of each feature against the user's own baseline. Users are never compared with each other. | Must | SUP; [6]; INT-3 | UT, PoC |
| FR-13 | Each day the system gives a fatigue-risk indicator (low, medium, high) from transparent rules over the Z-scores and the workload signals (sessions, breaks, after-hours minutes). The rules are kept in one configuration file. | Must | SUP; [1, 6]; INT-1 | UM, IT-1 |
| FR-14 | The system tells a deep focus pattern (typing speed variation at or below the user's usual level, window switches below it, a session of 90 minutes or more) apart from a fatigue pattern (more corrections, slower typing, more switches). | Must | SUP | UM |
| FR-15 | A supervised model (LightGBM or scikit-learn) can support the rules. The training labels (synthetic or volunteer self-reports) are documented. The model is used only if it is better than the rule-based detector (NFR-19). | Should | SUP; [5, 6] | EV |
| FR-16 | Local-only mode: the baseline, Z-scores and indicator are computed on the device. Only one daily level per user, under the pseudonymous ID, is sent to the server for the team totals. | Should | INT-6; ES [17] | PR-4 |

### Employee dashboard

| ID | Requirement | Priority | Source | Tests |
|---|---|---|---|---|
| FR-17 | The employee sees their own risk indicator for today and as a 7-day and 30-day trend. | Must | SUP; INT-1 | E2E-2 |
| FR-18 | The employee sees their work–rest balance: sessions, breaks, after-hours minutes and time per app category. | Must | SUP | E2E-2 |

### Task reordering

| ID | Requirement | Priority | Source | Tests |
|---|---|---|---|---|
| FR-19 | The task service reads tasks from the mock Jira/Linear client and suggests an order: demanding tasks in the user's own high-focus hours, routine tasks in lower-energy hours. | Must | SUP; INT-3 | UK, E2E-4 |
| FR-20 | Task suggestions are advice only. The system never changes tasks in the tracker by itself, and each suggestion shows its reason. | Must | INT-13 | UK, E2E-4 |

### Team view for managers and HR

| ID | Requirement | Priority | Source | Tests |
|---|---|---|---|---|
| FR-21 | A manager sees only team aggregates: number of people at each risk level, average after-hours minutes and the team trend. No names or personal values are shown. | Must | SUP; INT-7 | E2E-6 |
| FR-22 | Team or department data is shown only for groups with at least 5 active users on that day. Smaller groups are hidden. | Must | ES [15]; INT-12 | UT, PR-6 |
| FR-23 | No screen or API endpoint lets a manager, HR or an administrator see one person's data. | Must | SUP; ES [18]; INT-7 | UG, PR-6 |
| FR-24 | HR sees department and organisation trends (share of people at each risk level over time), with the same group-size rule. | Should | SUP | IT-7 |
| FR-25 | An employee can choose not to be counted in team aggregates. | Should | INT-9 | IT-8 |

### Alerts and recommendations

| ID | Requirement | Priority | Source | Tests |
|---|---|---|---|---|
| FR-26 | The employee gets a short daily summary at a time they choose (default 18:00). | Must | INT-10 | E2E-3 |
| FR-27 | After a continuous session of 90 minutes the tray icon changes to suggest a break. Pop-up messages are off by default. | Should | INT-10 | UA |
| FR-28 | The user can turn on do not disturb from the tray. While it is on, no notification is shown. | Must | INT-10 | UT |
| FR-29 | The user can snooze an alert and set a daily alert limit (default 2). A dismissed alert does not come back for the same episode. | Must | INT-10, INT-11 | UT, E2E-3 |
| FR-30 | Each alert and risk level states its reason: the 1–3 signals that changed most, and by how much, in plain words. | Must | [5]; INT-11 | UM, PoC |

### Privacy settings and data deletion

| ID | Requirement | Priority | Source | Tests |
|---|---|---|---|---|
| FR-31 | Before any data is collected, the user sees a consent screen that lists what is collected and who can see it. Nothing is collected until the user agrees. | Must | [13, 14]; INT-9 | UA, PR-7 |
| FR-32 | The user can pause and resume collection from the tray: for 30 minutes, until tomorrow, or until resumed. | Must | SUP; INT-8 | UA, IT-5 |
| FR-33 | The user can delete all their data. This removes local data and every server record linked to the user. | Must | SUP; [13, 14]; INT-8 | IT-6, E2E-5 |
| FR-34 | The user can withdraw consent at any time. Collection stops at once and deletion is offered. | Must | [13, 14] | PR-7 |
| FR-35 | A What BOND collects screen explains the data in plain words and shows the last batch that was sent. | Should | INT-14 | E2E-11 |

### Export

| ID | Requirement | Priority | Source | Tests |
|---|---|---|---|---|
| FR-36 | The employee can export all their own data (features, indicators, settings) as CSV and JSON. | Must | [13, 14]; SUP | E2E-8 |

### Agent account

| ID | Requirement | Priority | Source | Tests |
|---|---|---|---|---|
| FR-38 | The agent is linked to the user's account with a one-time pairing code and gets its own device token. Until then the user signs in to the agent with their account. | Should | UI | E2E-1 |
| FR-39 | Each signal category (typing, mouse, app switching, daily check-in) can be turned on or off separately, at onboarding and later. | Should | UI; INT-6 | E2E-1 |
| FR-40 | Every consent, pause and settings change is logged. The employee sees their own history; HR / Admin can export the log, which holds events only. | Should | UI; [14] | E2E-1 |

### Support and self-reports

| ID | Requirement | Priority | Source | Tests |
|---|---|---|---|---|
| FR-41 | The employee can send a support request to HR with a snapshot of their state and an optional note, and can withdraw it. HR sees the name, can add a private note and mark it followed up. This is the only exception to FR-23. | Should | UI; INT-9 | E2E-9 |
| FR-42 | Optional daily check-in (scale and optional note) in the dashboard, stored as a self-report visible only to the employee. The pilot uses a simpler one-question form (Verification Plan, 4.1). | Could | UI; [12] | E2E-10 |
| FR-43 | "Does this match how you feel?" answer on each alert, stored as a self-report. | Could | UI; [12] | E2E-3 |

### Working hours

| ID | Requirement | Priority | Source | Tests |
|---|---|---|---|---|
| FR-44 | Outside working hours the agent records only active minutes per hour, with no typing, mouse or app data. | Must | UI; INT-9 | UA, PR-5 |
| FR-45 | Team after-hours heatmap (day × hour). A cell is shown only if at least 5 people contributed. | Should | UI; INT-12 | UT, PR-6 |

### Dashboard details

| ID | Requirement | Priority | Source | Tests |
|---|---|---|---|---|
| FR-46 | Live session state: the dashboard shows the current focused time and can pause the agent; the agent sends a heartbeat every minute. | Should | UI | IT-5 |
| FR-47 | Trend view with an internal 0–100 fatigue index and the personal baseline band. | Should | UI; INT-1 | E2E-2 |

## 5. Non-functional requirements

Measured on the reference machine: 4-core CPU, 8 GB RAM, Windows 11 or macOS 13+.

### Privacy

| ID | Requirement | Priority | Source | Tests |
|---|---|---|---|---|
| NFR-01 | Typed text is never stored or sent. | Must | SUP; [13]; INT-5 | PR-1 |
| NFR-02 | No screenshots, screen or webcam recording, window titles, URLs or window content are captured. | Must | SUP; INT-5 | PR-2 |
| NFR-03 | Only aggregated features leave the device. Every batch matches the published batch schema, which has no field for single events. | Must | SUP; [13]; INT-6 | PR-3, CT, PoC |
| NFR-04 | Telemetry is stored under a pseudonymous user ID. Names and e-mail addresses are kept only in the gateway's account schema. | Should | [13] | IT-9 |
| NFR-05 | Aggregated data is deleted automatically after 90 days. An administrator can make this period shorter. | Should | [13] | IT-10 |

### Performance

| ID | Requirement | Priority | Source | Tests |
|---|---|---|---|---|
| NFR-06 | Agent CPU use is at most 2 % of one core on average over an 8-hour work day. | Must | SUP; INT-11 | PF-1 |
| NFR-07 | Agent memory use (RSS) is at most 100 MB. | Must | SUP; INT-11 | PF-1 |
| NFR-08 | A batch is processed and visible on the dashboard within 60 seconds of arrival (95th percentile). | Must | SUP | IT-4 |

### Reliability

| ID | Requirement | Priority | Source | Tests |
|---|---|---|---|---|
| NFR-09 | If the agent crashes, it restarts within 30 seconds. A crash never blocks the keyboard or mouse. | Must | INT-11 | PF-2 |
| NFR-10 | No batch is lost or counted twice: batches have unique IDs, the agent keeps up to 7 days offline, and the server ignores duplicates. | Should | SUP | IT-3 |

### Security

| ID | Requirement | Priority | Source | Tests |
|---|---|---|---|---|
| NFR-11 | All traffic between agent, dashboard and gateway uses TLS 1.2 or newer. | Must | [13] | PR-8 |
| NFR-12 | Every API call needs a JWT (access token valid for at most 15 minutes), and the gateway checks the role for every endpoint. | Must | SUP | UG |
| NFR-13 | Passwords are stored only as bcrypt or Argon2 hashes. | Must | [13] | UG |

### Usability

| ID | Requirement | Priority | Source | Tests |
|---|---|---|---|---|
| NFR-14 | Pause, resume and delete my data are each reachable in at most 2 clicks from the tray icon. | Must | INT-8 | E2E-5 |
| NFR-15 | On average a user gets at most 2 alerts per day. | Must | SUP; INT-10 | UT, E2E-3 |

### Explainability and wording

| ID | Requirement | Priority | Source | Tests |
|---|---|---|---|---|
| NFR-16 | Every alert and risk level comes with a reason (FR-30). | Must | [5]; INT-11 | UM |
| NFR-17 | Scoring is deterministic: the same data and rule file always give the same result. | Must | SUP | UM, PoC |
| NFR-18 | The interface never uses medical words such as diagnosis, burnout detected or depression. It speaks of indicators and risk. | Must | SUP; [1, 2] | UM, PoC |

### Detection quality

| ID | Requirement | Priority | Source | Tests |
|---|---|---|---|---|
| NFR-19 | Detection quality is measured on synthetic data with known episodes and on volunteer data with optional self-reports. Precision, recall and F1 are reported for BOND and for a rule-based detector on the same data. | Must | SUP; [6, 12] | EV, PoC |
| NFR-20 | The window length is checked: 5, 10 and 15-minute windows are compared for the share of insufficient data windows and for detection quality. | Should | [8] | EV |

### Compatibility and deployment

| ID | Requirement | Priority | Source | Tests |
|---|---|---|---|---|
| NFR-21 | The agent runs on Windows 10/11 and macOS 13 or newer. Linux support is optional. | Must | SUP | PF-4 |
| NFR-22 | The dashboard works in current Chrome, Firefox, Edge and Safari. | Should | SUP | E2E-12 |
| NFR-23 | The backend starts with one docker compose up command. | Must | SUP | PF-3 |

### Compliance with personal data law

| ID | Requirement | Priority | Source | Tests |
|---|---|---|---|---|
| NFR-24 | The design follows the GDPR Article 5 principles: lawfulness and transparency, purpose limitation, data minimisation, accuracy, storage limitation, integrity and confidentiality. | Must | [13] | PR-9 |
| NFR-25 | The system meets the rules of the Law of Kazakhstan on Personal Data on consent (NFR-25a), purpose (NFR-25b), access (NFR-25c) and deletion (NFR-25d). | Must | [14] | IT-6, PR-3, PR-7 |
| NFR-26 | Personal data of users is stored only in Kazakhstan, in a place the supervisor has confirmed as acceptable. | Proposed | [14] | IN |
| NFR-27 | The user is told that an algorithm computes the level and that no decision about them is made from it automatically. | Proposed | [14, 19] | E2E-1 |

There is no FR-37; the number was dropped in October and is not reused.

**Totals:** 46 functional (29 Must, 15 Should, 2 Could) and 27 non-functional (20 Must, 5 Should, 2 proposed as Must).

## 6. Acceptance criteria

Every Must requirement has one. FR-38 to FR-47 have one at every priority.

| ID | Acceptance criterion |
|---|---|
| FR-01 | Given the agent is running, when the user types secret-123 and the next batch is built, then the local store and the batch contain only timings and the two key classes, and no character of the string can be found in them. |
| FR-02 | Given a script that sends 300 key presses and 600 mouse moves in one window, when the window closes, then the batch shows 60 keystrokes/min and 120 mouse events/min (±2 %). |
| FR-03 | Given scripted input with dwell 100 ms, flight 200 ms and 10 % corrections, when the window closes, then the batch reports these values within ±5 ms and ±1 percentage point. |
| FR-05 | Given a script that changes the active window 12 times in one window, when the window closes, then the batch shows 12 switches. |
| FR-07 | Given 50 min of input, 10 min without input and 30 min of input, when the day summary is built, then it shows 2 sessions (50 and 30 min) and 1 break (10 min). |
| FR-08 | Given working hours 09:00–18:00, Mon–Fri, when the user is active 20 min at 22:00 on Tuesday and 30 min on Saturday, then the day summaries show 20 and 30 after-hours minutes. |
| FR-09 | Given the agent has run for 1 hour, when the local store and a memory dump are inspected, then no raw event older than the current window exists. |
| FR-10 | Given a window with 10 seconds of input, when it is scored, then it is marked insufficient data and the risk indicator does not change. |
| FR-11 | Given a new user, when fewer than 5 working days of data exist, then the dashboard shows calibrating and no risk level; when the 5th day is complete, then every feature has a baseline. |
| FR-12 | Given a baseline flight time of 200 ± 20 ms, when a window has a mean flight time of 240 ms, then its Z-score is 2.0. |
| FR-13 | Given the rule file and a fixed test day, when the indicator is computed, then it equals the level worked out by hand from the rules. |
| FR-14 | Given a synthetic week with one injected focus episode and one injected fatigue episode, when it is scored, then the first is labelled focus and the second fatigue. |
| FR-17 | Given a user with 30 days of data, when they open the dashboard, then they see today's level and both trends, and days with insufficient data are marked. |
| FR-18 | Given the test day of FR-07 and FR-08, when the user opens the dashboard, then the values shown equal the day summary. |
| FR-19 | Given two demanding and two routine tasks and a high-focus interval of 10:00–12:00, when the suggestion is built, then both demanding tasks are placed in 10:00–12:00. |
| FR-20 | Given a day of suggestions, when the mock client log is checked, then it contains no write calls, and every suggestion has a reason text. |
| FR-21 | Given a team of 6 active users, when the manager opens the team view, then it shows counts and averages only, and the API response contains no user IDs. |
| FR-22 | Given a team with 4 active users today, when the manager opens the team view, then it says not enough people to show data and the API returns no values. |
| FR-23 | Given a manager or admin token, when any personal endpoint (metrics, timeline, batches) is called for another user, then the gateway returns 403. |
| FR-26 | Given a summary time of 18:00, when 18:00 comes on a work day with data, then exactly one summary is shown. |
| FR-28 | Given do not disturb is on, when an alert condition happens, then nothing is shown and the alert is added to the next daily summary. |
| FR-29 | Given a limit of 2, when 3 alert conditions happen in one day, then only 2 alerts are shown; when an alert is dismissed, then it does not return until a new episode starts. |
| FR-30 | Given any alert, when it is shown, then it names at least one signal and its change, for example corrections +45 % compared with your usual level. |
| FR-31 | Given a fresh install, when the user has not agreed, then no events are captured and no batch is created or sent. |
| FR-32 | Given collection is running, when the user picks pause 30 min, then no events are captured for 30 minutes and capture then restarts by itself. |
| FR-33 | Given a user with 30 days of data, when they confirm delete my data, then within 24 hours the local store is empty, no rows for the user remain in any service schema, and the user sees a confirmation. |
| FR-34 | Given collection is running, when the user withdraws consent, then capture stops within 5 seconds and the delete dialog opens. |
| FR-36 | Given a user with data, when they press export, then they get CSV and JSON files with every stored record for that user and nothing about other users. |
| FR-38 | Given a valid code, when the agent sends it, then it gets a device token and the code stops working; a used or expired code is refused. |
| FR-39 | Given typing is off, when a batch is built, then all typing fields are null and the other fields are filled. |
| FR-40 | Given a user agrees, pauses and withdraws, when they open the history, then it shows three entries in this order and no metrics. |
| FR-41 | Given a sent request, when HR opens the list, then it shows the name, state and note only; when the employee withdraws it, then it disappears. |
| FR-42 | Given the check-in is open, when the user answers, then the answer is saved and only they can read it; Skip saves nothing. |
| FR-43 | Given an alert, when the user answers yes or no, then the answer is stored with that alert. |
| FR-44 | Given working hours 09:00–18:00, when the user types at 22:00, then the batch has active minutes and every typing, mouse and app field is null. |
| FR-45 | Given a cell with 4 people, when the heatmap opens, then the cell is hidden and the API returns no value for it. |
| FR-46 | Given collection is running, when the user presses Pause in the dashboard, then the agent stops within 5 seconds. |
| FR-47 | Given a user with a baseline, when they open the trend, then it shows the band, and the index is not shown as a headline number. |
| NFR-01 | Type a known 1,000-character text, then capture all network traffic and the local store for 1 hour: 0 matches of any 4-character part of the text. |
| NFR-02 | Code review finds no screen-capture, camera or window-title API calls; 1 hour of captured traffic contains 0 titles or URLs. |
| NFR-03 | 100 % of batches captured during a 1-hour run pass schema validation. |
| NFR-06 | Run the agent 8 hours with normal use on the reference machine and log CPU every 10 s: mean ≤ 2 %. |
| NFR-07 | In the same 8-hour run, maximum RSS ≤ 100 MB. |
| NFR-08 | Send 1,000 batches in the Docker Compose setup and measure arrival-to-dashboard time: 95th percentile ≤ 60 s. |
| NFR-09 | Kill the agent process 10 times: it restarts within 30 s each time and input keeps working. |
| NFR-11 | A TLS scan of the gateway finds no protocol older than TLS 1.2; plain HTTP is refused or redirected. |
| NFR-12 | An automated test of 100 % of endpoints: no token gives 401, a wrong role gives 403. |
| NFR-13 | The account table has no plain-text password; a test account's stored value is a valid bcrypt or Argon2 hash. |
| NFR-14 | Count clicks in the built application: ≤ 2 for each action. |
| NFR-15 | Over the volunteer evaluation period, the mean number of alerts per user per day is ≤ 2. |
| NFR-16 | Generate 50 alerts from test data: each names at least one signal and its change. |
| NFR-17 | Score the same test week 3 times: the results are identical. |
| NFR-18 | A search of all interface strings for the list of banned words returns 0 matches. |
| NFR-19 | The evaluation report has precision, recall and F1 for both detectors on both data sets. |
| NFR-21 | The acceptance tests of FR-01 to FR-10 pass on Windows 11 and on macOS 13 or newer. |
| NFR-23 | On a clean machine with Docker, all services reach a healthy state within 5 minutes. |
| NFR-24 | A checklist maps each of the six principles to at least one requirement in this document, and the tests of those requirements pass. |
| NFR-25 | a: the tests of FR-31 and FR-34 pass. b: the consent screen names the purpose, and the schema has no field outside it (PR-3). c: the test of FR-36 passes. d: the test of FR-33 passes. |
| NFR-26 | The deployment record names the location of every database and backup, and all of them are in Kazakhstan. |
| NFR-27 | The consent screen and the level explanation both contain this text. |

## 7. Traceability to use cases

Numbers and names are those of [`Use-cases.md`](Use-cases.md).

| Use case | Actor | Requirements |
|---|---|---|
| UC-01 View personal workload and risk status | Employee | FR-11, FR-13, FR-17, FR-18, FR-30, FR-46, FR-47, NFR-08, NFR-16, NFR-18 |
| UC-02 Receive and acknowledge an alert | Employee, System | FR-26, FR-27, FR-28, FR-29, FR-30, NFR-15, NFR-16 |
| UC-03 View recommendations | Employee | FR-19, FR-20, FR-27 |
| UC-04 Configure privacy and data sharing | Employee | FR-06, FR-16, FR-25, FR-31, FR-32, FR-34, FR-35, FR-38, FR-39, FR-40, FR-44, NFR-14, NFR-27 |
| UC-05 Delete own data | Employee | FR-33, FR-34, NFR-14, NFR-25 |
| UC-06 View aggregated team trends | Team lead / Manager, HR / Administrator, System | FR-21, FR-22, FR-23, FR-24, FR-45 |
| UC-07 Configure thresholds | Employee (own), HR / Administrator (organisation) | FR-07, FR-08, FR-22, FR-29, FR-40, NFR-05 |
| UC-08 Export report | Employee | FR-36 |
| UC-09 Request support | Employee, HR / Administrator | FR-41 |
| UC-10 Answer daily check-in | Employee, System | FR-42, FR-43 |
| No use case: background work of the system | System | FR-01–FR-05, FR-09, FR-10, FR-12, FR-14, FR-15, other NFR |

## References

[1] World Health Organization, "QD85 Burnout," ICD-11. https://icd.who.int/browse/2024-01/mms/en#129180281

[2] C. Maslach and M. P. Leiter, "Understanding the burnout experience: Recent research and its implications for psychiatry," *World Psychiatry*, vol. 15, no. 2, pp. 103–111, 2016, doi: 10.1002/wps.20311.

[3] L. M. Vizer, L. Zhou, and A. Sears, "Automated stress detection using keystroke and linguistic features: An exploratory study," *Int. J. Hum.-Comput. Stud.*, vol. 67, no. 10, pp. 870–886, 2009, doi: 10.1016/j.ijhcs.2009.07.005.

[4] L. Pepa, A. Sabatelli, L. Ciabattoni, A. Monteriù, F. Lamberti, and L. Morra, "Stress detection in computer users from keyboard and mouse dynamics," *IEEE Trans. Consum. Electron.*, vol. 67, no. 1, pp. 12–19, 2021, doi: 10.1109/TCE.2020.3045228.

[5] M. Naegelin et al., "An interpretable machine learning approach to multimodal stress detection in a simulated office environment," *J. Biomed. Inform.*, vol. 139, Art. no. 104299, 2023, doi: 10.1016/j.jbi.2023.104299.

[6] M. Naegelin et al., "One does not fit all: Detecting work-related stress from mouse, keyboard, and cardiac data in the field," *medRxiv*, preprint, 2025, doi: 10.1101/2025.08.02.25332538.

[7] S. Natnithikarat et al., "Drowsiness detection for office-based workload with mouse and keyboard data," 2019, arXiv:1909.04580.

[8] S. Unni, S. S. Gowda, and A. F. Smeaton, "An investigation into keystroke dynamics and heart rate variability as indicators of stress," 2021, arXiv:2111.09243.

[9] M. Grimes and J. Valacich, "Mind over mouse: The effect of cognitive load on mouse movement behavior," in *Proc. ICIS*, 2015. https://aisel.aisnet.org/icis2015/proceedings/HCI/9

[10] G.-E. Cha and B.-C. Min, "Correlation between unconscious mouse actions and human cognitive workload," in *CHI Extended Abstracts*, 2022, doi: 10.1145/3491101.3519658.

[11] G. Mark, D. Gudith, and U. Klocke, "The cost of interrupted work: More speed and stress," in *Proc. CHI*, 2008, pp. 107–110, doi: 10.1145/1357054.1357072.

[12] K. Lee et al., "Using digital phenotyping to understand health-related outcomes: A scoping review," *Int. J. Med. Inform.*, vol. 174, Art. no. 105061, 2023, doi: 10.1016/j.ijmedinf.2023.105061.

[13] Regulation (EU) 2016/679 (General Data Protection Regulation). https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng

[14] Republic of Kazakhstan, "On Personal Data and their Protection," Law No. 94-V, May 21, 2013, as amended. https://adilet.zan.kz/eng/docs/Z1300000094

[15] Microsoft, "Customize Viva Insights privacy settings." https://learn.microsoft.com/en-us/viva/insights/advanced/setup-maint/privacy-settings (accessed Oct. 23, 2026).

[16] Microsoft, "Microsoft Viva Insights." https://workplaceinsights.microsoft.com/?p=1953 (accessed Oct. 23, 2026).

[17] ActivityWatch, "Privacy policy." https://docs.activitywatch.net/en/latest/privacy.html (accessed Oct. 23, 2026).

[18] Time Doctor, "Employee privacy and safety concerns for Time Doctor users." https://help.timedoctor.com/article/102-employee-privacy-and-safety-concerns-for-time-doctor-users (accessed Oct. 23, 2026).

[19] Republic of Kazakhstan, "On Artificial Intelligence," Law No. 230-VIII, Nov. 17, 2025. https://adilet.zan.kz/eng/docs/Z2500000230
