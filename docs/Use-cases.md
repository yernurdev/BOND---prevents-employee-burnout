# BOND: Use Cases

![Use case diagram](../diagrams/export/use-cases.png)

## 1. Actors

| Actor | Description |
| :--- | :--- |
| Employee | Main user. Installs the agent, sees only their own data. |
| Team Lead / Manager | Sees team aggregates for groups of 5 or more active users. |
| HR / Administrator | Sees organisation trends; sets organisation thresholds and retention. |
| System (scheduler) | Scheduled jobs in the Telemetry Service. Build the daily summary, send alerts and refresh team aggregates. |

## 2. Use case list

| ID | Use case | Actors | Requirements |
| :--- | :--- | :--- | :--- |
| UC-01 | View personal workload and risk status | Employee | FR-11, FR-13, FR-17, FR-18, FR-30, NFR-08, NFR-16, NFR-18 |
| UC-02 | Receive and acknowledge an alert | Employee, System | FR-26, FR-27, FR-28, FR-29, FR-30, NFR-15, NFR-16 |
| UC-03 | View recommendations | Employee | FR-19, FR-20, FR-27 |
| UC-04 | Configure privacy and data sharing | Employee | FR-06, FR-25, FR-31, FR-32, FR-34, FR-35, NFR-14; proposed FR-38, FR-39, FR-40, FR-44 |
| UC-05 | Delete own data | Employee | FR-33, FR-34, NFR-14, NFR-25 |
| UC-06 | View aggregated team trends | Team Lead / Manager, HR / Administrator, System | FR-21, FR-22, FR-23, FR-24; proposed FR-45 |
| UC-07 | Configure thresholds | Employee (own), HR / Administrator (organisation) | FR-07, FR-08, FR-22, FR-29, NFR-05; proposed FR-40 |
| UC-08 | Export report | Employee, Team Lead / Manager | FR-36 (own data); team report: see note |
| UC-09 | Request support | Employee, HR / Administrator | proposed FR-41 |
| UC-10 | Answer daily check-in | Employee, System | proposed FR-42, FR-43 |

Relations: UC-03 *extends* UC-01 (recommendations are shown from the status view). UC-05 *extends* UC-04 (withdrawing consent offers deletion).

Requirement IDs marked *proposed* (FR-38–FR-47) come from the UI design and are listed in `docs/architecture.md`, Section 8. They are to be added to BURN-9.

**Note on UC-08.** The employee's export of their own data is FR-36 (Must). The team-report export for team leads was a Could requirement and was dropped from the short BURN-9 version. If the use case stays in the diagram, it should come back as a Could requirement that exports only what the team view shows.

## 3. Key scenarios

### UC-01 View personal workload and risk status

| | |
| :--- | :--- |
| **Actor** | Employee |
| **Precondition** | Consent given; at least 5 working days of data (baseline calibrated). |
| **Requirements** | FR-11, FR-13, FR-17, FR-18, FR-30, NFR-08, NFR-16, NFR-18 |

**Main flow**
1. The employee opens the web dashboard (or chooses *Open dashboard* in the tray).
2. The dashboard requests `GET /me/summary` and `GET /me/trend?days=7`.
3. The gateway checks the token and returns only this user's data.
4. The dashboard shows today's risk level (low / medium / high), the 7-day trend and the work–rest balance: sessions, breaks, after-hours minutes, time per app category.
5. Next to the level, the dashboard shows the reason: the 1–3 signals that changed most compared with the user's own baseline.
6. The employee switches to the 30-day trend.

**Alternative flows**
- *1a. Baseline not ready (fewer than 5 working days):* the dashboard shows *calibrating* and no risk level. Work–rest numbers are still shown.
- *4a. Day with too little input (reading, meetings):* windows are marked *insufficient data* and the day is shown as such, not as low or high risk (FR-10).
- *4b. Server not reachable:* the dashboard shows the last saved data with its time and a note that it is not up to date.

### UC-02 Receive and acknowledge an alert

| | |
| :--- | :--- |
| **Actors** | System (scheduler) starts it; Employee |
| **Precondition** | Consent given; baseline calibrated; alerts not turned off. |
| **Requirements** | FR-26, FR-27, FR-28, FR-29, FR-30, NFR-15, NFR-16 |

**Main flow**
1. The ML Service returns a medium or high risk result with reasons for the current day.
2. The Telemetry Service checks the employee's settings: do-not-disturb is off and today's alert count is below the limit (default 2).
3. The Telemetry Service passes the alert to the gateway, which sends it to the desktop agent over the agent channel and to the dashboard over WebSocket.
4. The agent shows a quiet OS notification and updates its tray status window, for example *Corrections +45 % and typing speed −20 % compared with your usual level. Consider a short break.*
5. The employee opens the alert details: *Why am I seeing this?* (the signals behind it, with the note *This is not a medical diagnosis*) and *What might help* (take a 10-minute break, move the next deep-work task, request support).
6. The employee answers *Does this match how you feel?* (optional) and closes the alert. Its state becomes *acknowledged*.

**Alternative flows**
- *2a. Do-not-disturb is on:* nothing is shown. The alert is added to the next daily summary.
- *2b. Daily limit reached:* nothing is shown. The alert goes to the daily summary.
- *5a. The employee snoozes:* the alert comes back after the chosen time, once.
- *5b. The employee dismisses:* the alert does not come back for the same episode.
- *Scheduled daily summary:* at the employee's chosen time (default 18:00) the Telemetry Service sends one short summary of the day (FR-26).

### UC-04 Configure privacy and data sharing

| | |
| :--- | :--- |
| **Actor** | Employee |
| **Precondition** | Agent installed. |
| **Requirements** | FR-06, FR-25, FR-31, FR-32, FR-34, FR-35, NFR-14; proposed FR-38, FR-39, FR-40, FR-44 |

**Main flow**
1. On first start the desktop agent shows a pairing code and opens onboarding in the dashboard. The employee signs in and the agent is linked to the account (FR-38).
2. Step 1 explains what BOND does and never does. Step 2 lists the categories (typing rhythm, mouse movement, app switching, daily check-in), each with its own switch. Step 3 sets working hours and days.
3. The employee agrees. Collection starts only for the enabled categories and is logged in the consent history (FR-31, FR-39, FR-40).
4. Later, the employee opens *Privacy & data* in the dashboard or the tray.
5. The employee can switch categories on or off, pause collection (30 minutes, for today, until resumed), exclude applications and opt out of team aggregates. The gateway sends the change to the agent over the agent channel.
6. The employee opens *What BOND collects* and sees the last batch that was sent, and the consent history with every change.
7. Changes take effect at once. The agent saves them in its local store and shows the new state in the tray.

**Alternative flows**
- *3a. The employee does not agree:* nothing is captured or sent. The app stays idle and asks again only when opened.
- *5a. The employee withdraws consent:* collection stops within 5 seconds and the delete dialog opens (continues as UC-05).
- *5b. Pause ends:* collection restarts by itself after the chosen time.
- *Outside working hours:* the agent records only active minutes per hour, never typing or mouse rhythm (FR-44).

### UC-05 Delete own data

| | |
| :--- | :--- |
| **Actor** | Employee |
| **Precondition** | The employee has stored data. |
| **Requirements** | FR-33, FR-34, NFR-14, NFR-25 |

**Main flow**
1. The employee chooses *Delete my data* in the tray (at most 2 clicks).
2. The agent shows what will be deleted and asks for confirmation.
3. The agent stops collecting and clears the local store and outbox.
4. The agent calls `DELETE /me/data`. The gateway asks the Telemetry and Task services over gRPC to delete everything in their schemas: windows, baselines, daily results, suggestions, alerts and settings.
5. Within 24 hours all records linked to the user are gone. The agent and the dashboard show a confirmation.

**Alternative flows**
- *2a. The employee cancels:* nothing changes.
- *4a. Server not reachable:* local data is deleted at once. The server request is kept and retried until it succeeds, and the tray shows *server deletion pending*.
- *Team aggregates already published:* past group counts do not identify the person (groups of 5+) and are not recomputed.

### UC-06 View aggregated team trends

| | |
| :--- | :--- |
| **Actors** | Team Lead / Manager; HR / Administrator; System (refreshes aggregates) |
| **Precondition** | The user is logged in with the team lead or HR role. |
| **Requirements** | FR-21, FR-22, FR-23, FR-24; proposed FR-45 |

**Main flow**
1. Each night the Telemetry Service runs its scheduled job to update team aggregates.
2. The team lead opens the web dashboard and selects their team.
3. The gateway checks the role and returns `GET /teams/{id}/aggregate`.
4. The dashboard shows how many people are at each risk level, the average after-hours minutes and the team trend. No names and no personal values are shown.
5. The team lead opens *After-hours* and sees the heatmap of after-hours activity by day and hour, with the note that it shows where the week runs long, not who works late.
6. HR opens *Organisation* and sees the share of people at each level per department over time.

**Alternative flows**
- *3a. Fewer than 5 active users that day:* the view says *not enough people to show data*, and the API returns no values.
- *3c. Team with fewer than 5 active people (for example a team of 3):* it is listed as *not enough people* and cannot be opened.
- *5a. Heatmap cell with fewer than 5 contributors:* the cell is hidden.
- *3b. Team lead tries a personal endpoint (for example `/users/{id}/metrics`):* the gateway returns 403.
- *Employees who opted out of team aggregates* (FR-25) are not counted. If this brings the group below 5, rule 3a applies.

### UC-09 Request support

| | |
| :--- | :--- |
| **Actors** | Employee (starts it); HR / Administrator |
| **Precondition** | The employee is signed in. |
| **Requirements** | proposed FR-41; exception to FR-23 |

**Main flow**
1. On the alert details page the employee chooses *Talk to someone — request support*.
2. The dashboard explains what will be shared: their name, their current state (for example *Elevated*) and an optional note. Nothing is sent automatically.
3. The employee writes an optional note and confirms.
4. The gateway saves the request with a snapshot of the state at that moment and logs the action in the consent history.
5. HR opens *Support requests* and sees the request with the name, state, time and note.
6. HR contacts the employee, adds a private note and marks the request *followed up*.

**Alternative flows**
- *3a. The employee cancels:* nothing is saved or sent.
- *5a. The employee withdraws the request before HR opens it:* it disappears from the HR list.
- HR sees only the snapshot sent with the request, never the employee's trend or later data.
- Managers do not see support requests.

### UC-10 Answer daily check-in

| | |
| :--- | :--- |
| **Actors** | System (offers it); Employee |
| **Precondition** | Daily check-in is switched on in the employee's privacy settings. |
| **Requirements** | proposed FR-42, FR-43 |

**Main flow**
1. Once a day, at the summary time, the dashboard offers *How's today treating you?*.
2. The employee moves the slider and may add a short note.
3. The employee presses *Submit*. The answer is stored as a self-report visible only to the employee.
4. If the employee agreed to take part in the evaluation, the ML Service uses the answer as a reference label (NFR-19).

**Alternative flows**
- *2a. The employee presses Skip:* nothing is stored and the check-in is not shown again that day.
- *Check-in switched off:* it is never offered.

