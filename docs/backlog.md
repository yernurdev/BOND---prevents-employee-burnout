# Product backlog

Ordered by priority, then by the week in [`project-management.md`](project-management.md). Full texts and acceptance criteria are in [`BOND_Requirements.md`](BOND_Requirements.md). *Not planned* items have no hours in this course.

| # | ID | Item | Priority | When | Tests |
|---|---|---|---|---|---|
| 1 | FR-01 | The agent records the time of each key press and release | Must | agent code merged | UA, PR-1 |
| 2 | FR-02 | The agent measures input intensity for each 5-minute window: keystrokes per minute, mouse events per minute and active minutes | Must | agent code merged | UA |
| 3 | FR-03 | The agent computes typing features for each window: mean and variance of dwell time and flight time, and the correction rate | Must | agent code merged | UA |
| 4 | FR-10 | A window with less than 30 active seconds is marked insufficient data and is not used for scoring | Must | agent code merged | UA, PoC |
| 5 | FR-09 | Every 5 minutes the agent turns raw events into aggregated features and removes the raw events | Must | week 4 | UA, PR-3 |
| 6 | FR-11 | The system builds a personal baseline (mean and standard deviation of each feature) from the user's first 5 working days | Must | week 4 | UT, PoC |
| 7 | FR-17 | The employee sees their own risk indicator for today and as a 7-day and 30-day trend | Must | week 4 | E2E-2 |
| 8 | FR-31 | Before any data is collected, the user sees a consent screen that lists what is collected and who can see it | Must | week 4 | UA, PR-7 |
| 9 | NFR-03 | Only aggregated features leave the device | Must | week 4 | PR-3, CT, PoC |
| 10 | NFR-12 | Every API call needs a JWT (access token valid for at most 15 minutes), and the gateway checks the role for every endpoint | Must | week 4 | UG |
| 11 | NFR-23 | The backend starts with one docker compose up command | Must | week 4 | PF-3 |
| 12 | FR-12 | For each window the system computes a Z-score of each feature against the user's own baseline | Must | week 5 | UT, PoC |
| 13 | FR-13 | Each day the system gives a fatigue-risk indicator (low, medium, high) from transparent rules over the Z-scores and the workload signals (sessions, breaks, after-hours minutes) | Must | week 5 | UM, IT-1 |
| 14 | FR-14 | The system tells a deep focus pattern (typing speed variation at or below the user's usual level, window switches below it, a session of 90 minutes or more) apart from a fatigue pattern (more corrections, slower typing, more switches) | Must | week 5 | UM |
| 15 | FR-30 | Each alert and risk level states its reason: the 1–3 signals that changed most, and by how much, in plain words | Must | week 5 | UM, PoC |
| 16 | FR-32 | The user can pause and resume collection from the tray: for 30 minutes, until tomorrow, or until resumed | Must | week 5 | UA, IT-5 |
| 17 | FR-34 | The user can withdraw consent at any time | Must | week 5 | PR-7 |
| 18 | NFR-09 | If the agent crashes, it restarts within 30 seconds | Must | week 5 | PF-2 |
| 19 | NFR-14 | Pause, resume and delete my data are each reachable in at most 2 clicks from the tray icon | Must | week 5 | E2E-5 |
| 20 | NFR-16 | Every alert and risk level comes with a reason (FR-30) | Must | week 5 | UM |
| 21 | NFR-17 | Scoring is deterministic: the same data and rule file always give the same result | Must | week 5 | UM, PoC |
| 22 | NFR-18 | The interface never uses medical words such as diagnosis, burnout detected or depression | Must | week 5 | UM, PoC |
| 23 | NFR-19 | Detection quality is measured on synthetic data with known episodes and on volunteer data with optional self-reports | Must | week 5 | EV, PoC |
| 24 | NFR-21 | The agent runs on Windows 10/11 and macOS 13 or newer | Must | week 5 | PF-4 |
| 25 | FR-05 | The agent counts switches between active windows in each window | Must | week 6 | UA |
| 26 | FR-23 | No screen or API endpoint lets a manager, HR or an administrator see one person's data | Must | week 6 | UG, PR-6 |
| 27 | FR-26 | The employee gets a short daily summary at a time they choose (default 18:00) | Must | week 6 | E2E-3 |
| 28 | FR-33 | The user can delete all their data | Must | week 6 | IT-6, E2E-5 |
| 29 | FR-36 | The employee can export all their own data (features, indicators, settings) as CSV and JSON | Must | week 6 | E2E-8 |
| 30 | NFR-13 | Passwords are stored only as bcrypt or Argon2 hashes | Must | week 6 | UG |
| 31 | NFR-15 | On average a user gets at most 2 alerts per day | Must | week 6 | UT, E2E-3 |
| 32 | FR-07 | The agent detects work sessions and breaks | Must | week 7 | UA |
| 33 | FR-08 | The agent measures after-hours work: active minutes outside the working hours and days set by the user | Must | week 7 | UA |
| 34 | FR-18 | The employee sees their work–rest balance: sessions, breaks, after-hours minutes and time per app category | Must | week 7 | E2E-2 |
| 35 | FR-21 | A manager sees only team aggregates: number of people at each risk level, average after-hours minutes and the team trend | Must | week 7 | E2E-6 |
| 36 | FR-22 | Team or department data is shown only for groups with at least 5 active users on that day | Must | week 7 | UT, PR-6 |
| 37 | FR-44 | Outside working hours the agent records only active minutes per hour, with no typing, mouse or app data | Must | week 7 | UA, PR-5 |
| 38 | NFR-08 | A batch is processed and visible on the dashboard within 60 seconds of arrival (95th percentile) | Must | week 7 | IT-4 |
| 39 | NFR-11 | All traffic between agent, dashboard and gateway uses TLS 1.2 or newer | Must | week 7 | PR-8 |
| 40 | NFR-01 | Typed text is never stored or sent | Must | week 8 | PR-1 |
| 41 | NFR-02 | No screenshots, screen or webcam recording, window titles, URLs or window content are captured | Must | week 8 | PR-2 |
| 42 | NFR-06 | Agent CPU use is at most 2 % of one core on average over an 8-hour work day | Must | week 8 | PF-1 |
| 43 | NFR-07 | Agent memory use (RSS) is at most 100 MB | Must | week 8 | PF-1 |
| 44 | NFR-24 | The design follows the GDPR Article 5 principles: lawfulness and transparency, purpose limitation, data minimisation, accuracy, storage limitation, integrity and confidentiality | Must | week 8 | PR-9 |
| 45 | NFR-25 | The system meets the rules of the Law of Kazakhstan on Personal Data on consent (NFR-25a), purpose (NFR-25b), access (NFR-25c) and deletion (NFR-25d) | Must | week 8 | IT-6, PR-3, PR-7 |
| 46 | FR-19 | The task service reads tasks from the mock Jira/Linear client and suggests an order: demanding tasks in the user's own high-focus hours, routine tasks in lower-energy hours | Must | week 9 | UK, E2E-4 |
| 47 | FR-20 | Task suggestions are advice only | Must | week 9 | UK, E2E-4 |
| 48 | FR-28 | The user can turn on do not disturb from the tray | Must | week 9 | UT |
| 49 | FR-29 | The user can snooze an alert and set a daily alert limit (default 2) | Must | week 9 | UT, E2E-3 |
| 50 | NFR-26 | Personal data of users is stored only in Kazakhstan, in a place the supervisor has confirmed as acceptable | Proposed | week 5 | IN |
| 51 | NFR-27 | The user is told that an algorithm computes the level and that no decision about them is made from it automatically | Proposed | week 6 | E2E-1 |
| 52 | FR-04 | The agent computes mouse speed and the number of direction changes for each window | Should | agent code merged | UA |
| 53 | NFR-04 | Telemetry is stored under a pseudonymous user ID | Should | week 4 | IT-9 |
| 54 | NFR-10 | No batch is lost or counted twice: batches have unique IDs, the agent keeps up to 7 days offline, and the server ignores duplicates | Should | week 4 | IT-3 |
| 55 | FR-24 | HR sees department and organisation trends (share of people at each risk level over time), with the same group-size rule | Should | week 9 | IT-7 |
| 56 | FR-06 | The agent finds the category of the active application on the device (Development, Communication, Documents, Browser, Meetings, Other) from the process name | Should | not planned | UA, PR-2 |
| 57 | FR-15 | A supervised model (LightGBM or scikit-learn) can support the rules | Should | not planned | EV |
| 58 | FR-16 | Local-only mode: the baseline, Z-scores and indicator are computed on the device | Should | not planned | PR-4 |
| 59 | FR-25 | An employee can choose not to be counted in team aggregates | Should | not planned | IT-8 |
| 60 | FR-27 | After a continuous session of 90 minutes the tray icon changes to suggest a break | Should | not planned | UA |
| 61 | FR-35 | A What BOND collects screen explains the data in plain words and shows the last batch that was sent | Should | not planned | E2E-11 |
| 62 | FR-38 | The agent is linked to the user's account with a one-time pairing code and gets its own device token | Should | not planned | E2E-1 |
| 63 | FR-39 | Each signal category (typing, mouse, app switching, daily check-in) can be turned on or off separately, at onboarding and later | Should | not planned | E2E-1 |
| 64 | FR-40 | Every consent, pause and settings change is logged | Should | not planned | E2E-1 |
| 65 | FR-41 | The employee can send a support request to HR with a snapshot of their state and an optional note, and can withdraw it | Should | not planned | E2E-9 |
| 66 | FR-45 | Team after-hours heatmap (day × hour) | Should | not planned | UT, PR-6 |
| 67 | FR-46 | Live session state: the dashboard shows the current focused time and can pause the agent; the agent sends a heartbeat every minute | Should | not planned | IT-5 |
| 68 | FR-47 | Trend view with an internal 0–100 fatigue index and the personal baseline band | Should | not planned | E2E-2 |
| 69 | NFR-05 | Aggregated data is deleted automatically after 90 days | Should | not planned | IT-10 |
| 70 | NFR-20 | The window length is checked: 5, 10 and 15-minute windows are compared for the share of insufficient data windows and for detection quality | Should | not planned | EV |
| 71 | NFR-22 | The dashboard works in current Chrome, Firefox, Edge and Safari | Should | not planned | E2E-12 |
| 72 | FR-42 | Optional daily check-in (scale and optional note) in the dashboard, stored as a self-report visible only to the employee | Could | not planned | E2E-10 |
| 73 | FR-43 | "Does this match how you feel?" answer on each alert, stored as a self-report | Could | not planned | E2E-3 |
