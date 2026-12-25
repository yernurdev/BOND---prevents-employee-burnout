# Verification and Evaluation Plan

**BOND: An Intelligent Service for Preventing Professional Burnout and Optimizing Employee Workload Based on Analysis of Computer Work Patterns**

Baktiyar Kuanysh, Yernur Syrlibayev. Astana IT University
October 2026

---

## 1. Purpose

This plan describes how we test BOND and how we measure if it works. Requirement IDs come from `docs/BOND_Requirements.md`.

BOND gives fatigue indicators, not a diagnosis. So we compare its alerts with known test episodes and with what users report. We do not measure “burnout detection accuracy”.

## 2. Tests

### 2.1 Unit tests

Run in CI on every push. Goal: at least 70 % line coverage in the core modules.

| Part | Tool | What we check | Requirements |
|---|---|---|---|
| Desktop agent | pytest | Keys are stored only as *correction* or *other*; features (dwell, flight, corrections, mouse, switches) are correct on scripted input; 5-minute windows, sessions, breaks and after-hours minutes; nothing is collected before consent, during a pause or for a category that is off. | FR-01–FR-10, FR-31, FR-32, FR-39, FR-44, NFR-01 |
| Telemetry Service | go test | Baseline after 5 working days; Z-scores on fixed inputs; team data hidden for groups under 5; alert limit, snooze and do-not-disturb. | FR-11, FR-12, FR-21, FR-22, FR-28, FR-29, FR-45, NFR-15 |
| API Gateway | go test | Token and role check on every route; 403 for personal data with manager, HR or admin tokens; batch schema check; password hashing; a device token gives a JWT valid for at most 15 minutes, a device token sent directly to an API route gives 401, and a revoked device token cannot get a new JWT. | FR-23, FR-38, NFR-03, NFR-12, NFR-13 |
| ML Service | pytest | Risk level and focus/fatigue pattern on fixed inputs; same input gives the same result; each alert has 1–3 reasons and no medical words. | FR-13, FR-14, FR-30, NFR-16–NFR-18 |
| Task Service | go test | Hard tasks go into high-focus hours; no writes to the mock tracker. | FR-19, FR-20 |
| Dashboard | Vitest | Correct states (calibrating, insufficient data, not enough people); Admin tab hidden for managers. | FR-17, FR-18, FR-22 |

### 2.2 Integration tests

Run in CI with Docker Compose. A replay driver feeds recorded or synthetic input into the agent instead of pynput, so every run gives the same result.

| ID | Test | Pass condition | Requirements |
|---|---|---|---|
| IT-1 | One synthetic day goes through agent → gateway → telemetry → ML Service. | The daily level and reasons match the expected values. | FR-09–FR-14, FR-30 |
| IT-2 | The calls between the backend and the ML Service are tested with valid and invalid messages. | Invalid messages are refused; valid ones give the defined result. | Objective 4 |
| IT-3 | Each batch is sent twice; the network is cut for 1 hour. | No duplicates; no lost batches. | NFR-10 |
| IT-4 | 1,000 batches are sent. | 95 % reach the dashboard within 60 s. | NFR-08 |
| IT-5 | Pause is pressed in the dashboard. | The agent stops within 5 s. | FR-32, FR-46 |
| IT-6 | A user with 30 days of data deletes everything. | No data left in any schema within 24 h. | FR-33, NFR-25 |
| IT-7 | An HR account asks for trends of a department with 6 people and one with 4. | Shares per level for the first; no values for the second. | FR-24 |
| IT-8 | One of 6 people opts out of team totals. | The totals count 5 people. | FR-25 |
| IT-9 | The telemetry schema is searched for the names and e-mails of all test users. | Nothing is found. | NFR-04 |
| IT-10 | Windows older than 90 days exist when the clean-up job runs. | They are deleted; newer ones stay. | NFR-05 |

### 2.3 End-to-end tests

One Playwright test per use case, run on the full system before each release.

| ID | Use case | Pass condition | Requirements |
|---|---|---|---|
| E2E-1 | UC-04 Onboarding and privacy | Agent is paired; only switched-on categories are collected; each step is in the consent history. | FR-31, FR-38–FR-40 |
| E2E-2 | UC-01 View status | Level, reason and 7/30-day trend are shown; a new user sees *calibrating*. | FR-17, FR-18, FR-47 |
| E2E-3 | UC-02 Alert | Daily summary comes at the set time; at most 2 alerts a day; snooze works; feedback is saved. | FR-26, FR-29, FR-43, NFR-15 |
| E2E-4 | UC-03 Recommendations | Task suggestions have reasons; the tracker is not changed. | FR-19, FR-20 |
| E2E-5 | UC-05 Delete data | Same result as IT-6; delete is reachable in 2 clicks from the tray. | FR-33, NFR-14 |
| E2E-6 | UC-06 Team view | A team of 12 shows aggregates; a team of 3 cannot be opened; small heatmap cells are hidden. | FR-21–FR-23, FR-45 |
| E2E-7 | UC-07 Settings | Retention can be changed; group size under 5 is refused; managers cannot open Admin. | FR-22, FR-40, NFR-12 |
| E2E-8 | UC-08 Export | The file has all of the user’s own data and nothing about others. | FR-36 |
| E2E-9 | UC-09 Support request | HR sees only the request (name, state, note); withdrawn requests disappear. | FR-41 |
| E2E-10 | UC-10 Check-in | The answer is saved and visible only to the user; *Skip* saves nothing. | FR-42 |
| E2E-11 | UC-04 What BOND collects | The screen shows the last sent batch and explains each field. | FR-35 |
| E2E-12 | UC-01 in four browsers | E2E-2 passes in Chrome, Firefox, Edge and Safari. | NFR-22 |

### 2.4 Privacy checks

Run before each release. Any failure blocks the release.

| ID | Check | Pass condition | Requirements |
|---|---|---|---|
| PR-1 | Type a known 1,000-character text; record all traffic (mitmproxy) and the local files for 1 hour. | The text, or any 4-character part of it, is never found. | NFR-01 |
| PR-2 | Search the code for screen, camera and window-title APIs; record traffic while opening known sites. | No such calls; no titles or URLs in traffic or storage. | NFR-02 |
| PR-3 | Check every sent batch against the schema. | 100 % valid; no raw-event fields; no raw events kept on disk. | FR-09, NFR-03 |
| PR-4 | Turn on local-only mode and record traffic. | Only one daily level under the pseudonymous ID leaves the computer. | FR-16 |
| PR-5 | Use the computer at 22:00. | Only active minutes are saved, no typing or mouse data. | FR-44 |
| PR-6 | Call every endpoint with manager, HR and admin tokens; open teams and heatmap cells with 1–4 people. | No personal data and no small-group data are returned. | FR-22, FR-23, FR-45 |
| PR-7 | Collect before consent, withdraw consent, delete data. | Nothing before consent; collection stops within 5 s; deletion complete. | FR-31, FR-33, FR-34, NFR-25 |
| PR-8 | TLS scan of the gateway. | TLS 1.2 or newer only. | NFR-11 |
| PR-9 | GDPR Article 5 checklist. | Each principle is linked to a tested requirement. | NFR-24 |

### 2.5 Performance tests

| ID | Test | Pass condition | Requirements |
|---|---|---|---|
| PF-1 | Agent runs 8 hours with normal office work; CPU and memory logged every 10 s (psutil). | Average CPU ≤ 2 % of one core; memory ≤ 100 MB. | NFR-06, NFR-07 |
| PF-2 | Agent process is killed 10 times. | Restarts within 30 s; keyboard and mouse keep working. | NFR-09 |
| PF-3 | `docker compose up` on a clean machine. | All services healthy within 5 minutes. | NFR-23 |
| PF-4 | Agent runs on Windows 11 and macOS 13+. | All agent tests pass on both. | NFR-21 |

### 2.6 Usability test

- **Who:** 5 people. At least one tests the manager view. We will ask the interviewees who agreed to be contacted, and students or office workers we know.
- **How:** 30–40 minutes each, thinking aloud, with demo data so every screen has content.
- **Tasks:** set up the agent; find today’s level and why; pause for today; snooze an alert; answer the check-in; download and delete data; (manager) find the busiest after-hours time.
- **We measure:** task success, time, errors, the SUS questionnaire [3] and five short questions (Section 3.2).
- **Goal:** at least 80 % of tasks done; SUS of 68 or more; nobody thinks their manager can see their personal data.

## 3. Metrics

### 3.1 Alert quality

| Metric | Meaning | Goal |
|---|---|---|
| Precision | Of the days BOND flags, how many are real fatigue days in the reference data | Higher than the baseline |
| Recall | Of the real fatigue days, how many BOND flags | Higher than the baseline |
| F1 | Balance of precision and recall | Higher than the baseline (NFR-19) |
| False alerts | Alerts on normal days, per user per week | At most 1 on synthetic data |
| Alerts per day | Average per user | At most 2 (NFR-15) |
| Lead time | How long before the fatigue peak (synthetic) or a low check-in (pilot) the first alert came | Median of 0 or more hours |

We use the baseline as the bar instead of a fixed accuracy number. Field studies with keyboard and mouse data show low results [1], so a fixed number would not be realistic. The LightGBM model is used only if it beats the rules (FR-15).

### 3.2 Usefulness

- SUS (0–100) [3] after the usability test and after the pilot.
- Five questions (1 = disagree, 5 = agree), goal 3.5 or more each:
  1. Alerts came at a good time.
  2. The reasons made sense.
  3. I could act on the advice.
  4. I trust that my manager cannot see my data.
  5. I would keep using BOND.

### 3.3 Overhead and coverage

- Agent CPU ≤ 2 %, memory ≤ 100 MB; dashboard update within 60 s.
- Share of 5-, 10- and 15-minute windows with too little data (NFR-20). Real typing comes in bursts [4].
- 100 % of Must requirements and at least 80 % of Should requirements have a passing test.

## 4. Data and test conditions

### 4.1 Data

| Data | Description | How we use it |
|---|---|---|
| Synthetic | Our generator: 200 users, 8 weeks each, each with their own normal level. We add labelled fatigue, focus, low-input days (reading, meetings), keyboard-layout changes and after-hours work. | Main evaluation, because the true labels are known. |
| SWELL-KW [2] | Public dataset: 25 people doing office tasks for about 3 hours under normal work, email interruptions and time pressure. Includes keyboard, mouse and app logs and stress self-reports. | To check that our features change under stress. Reported separately, because it measures short-term stress, not fatigue over days. |
| Pilot | 5–10 volunteers run the agent for about two weeks (weeks 6–7 of the course), with written consent. The first 5 working days build the baseline, the next days are scored. Once a day they answer one question: *Were you tired today? yes / no / skip.* Data stays on their computer; we get totals only (`privacy-data-flow.md`). | False alerts against the answers, the size of the real shift, usefulness. Too short for a reliable F1. |

The field dataset of Naegelin et al. [1] is available only on request. If we get access, we will use it in the same way as SWELL-KW.

### 4.2 Splits

- **Status:** the proof of concept in `src/ml/poc` already uses the generated data, the split, the baseline and the metrics below, with 40 working days per user.
- **Synthetic:** split by user, 60 % train / 20 % validation / 20 % test, so test users are never seen in training. The first 5 working days of each user only build the baseline.
- **Pilot:** too small for a fixed split. We leave one person out at a time, as in [1], and within each person the first 5 working days are the baseline and the later days are for testing.
- Thresholds are tuned on validation data only.

### 4.3 Hardware and runs

| Item | Setup |
|---|---|
| Agent | Windows 11 and macOS 13+, 4-core CPU, 8 GB RAM, the same office workload each time |
| Backend and training | Docker Compose and Jupyter on one laptop (8 cores, 16 GB RAM), no GPU |
| Synthetic evaluation | 5 runs with different random seeds; mean ± standard deviation |
| Agent overhead | 3 runs of 8 hours on each OS |
| Pilot | 5–10 volunteers run the agent for about two weeks (weeks 6–7 of the course), with written consent. The first 5 working days build the baseline, the next days are scored. Once a day they answer one question: *Were you tired today? yes / no / skip.* Data stays on their computer; we get totals only (`privacy-data-flow.md`). | False alerts against the answers, the size of the real shift, usefulness. Too short for a reliable F1. |

## 5. Baseline

The baseline is a simple rule-based detector that uses only hours and breaks, without typing or mouse data:

| Rule | Condition |
|---|---|
| Long day | More than 9 active hours today |
| Few breaks | No 5-minute break in 2 hours, at least twice today |
| Late work | More than 60 after-hours minutes today |
| Heavy week | More than 45 active hours in the last 5 working days |

One rule met gives *medium*, two or more give *high*. Alerts follow the same daily limit as BOND.

We compare it with BOND’s rules (personal baseline and Z-scores) and, if used, with the LightGBM model, on the same users and days. This shows whether typing and mouse patterns add anything over just counting hours.

## 6. Objectives, metrics and tests

| # | Objective (proposal) | Metric | Test |
|---|---|---|---|
| 1 | Requirements | Must requirements with a passing test: 100 % | Traceability check |
| 2 | Literature review | References that open: 100 % | Reference check before submission |
| 3 | Comparison of existing systems | All criteria filled with a source | Re-check of vendor pages before the defence |
| 4 | Architecture and contracts | Calls between services covered by tests: 100 % | IT-2 |
| 5 | Desktop agent | Correct features; CPU ≤ 2 %; memory ≤ 100 MB | Agent unit tests, PF-1, PF-2, PF-4 |
| 6 | Privacy by design | Leaks of content or personal data: 0 | PR-1–PR-9 |
| 7 | Go backend | Correct Z-scores; 95 % of updates within 60 s; 403 for personal data | Unit tests, IT-1, IT-4 |
| 8 | ML service | Precision, recall, F1, false alerts, lead time vs the baseline | Evaluation (Sections 3–5) |
| 9 | Task reordering | Hard tasks placed in focus hours on synthetic data: 100 %; suggestions accepted in the pilot | Unit tests, E2E-4 |
| 10 | Web dashboard | SUS ≥ 68; tasks done ≥ 80 % | Usability test, E2E-1–E2E-10 |
| 11 | Docker, CI/CD, evaluation | Start within 5 minutes; CI passes; evaluation report written | PF-3, CI, report review |

## 7. Limits

- Synthetic data follows our own idea of fatigue. Good results there show the system works as designed, not that it matches real fatigue.
- SWELL-KW measures short-term stress in a lab, not fatigue over days.
- The pilot is small, and self-reports are subjective [5].
- Five usability testers find the main problems but do not give an exact SUS score.

## References

1. M. Naegelin, R. P. Weibel, J. I. Kerr, F. von Wangenheim, V. R. Schinazi, R. La Marca, C. Hoelscher, U. M. Nater, and A. Ferrario, “One does not fit all: Detecting work-related stress from mouse, keyboard, and cardiac data in the field,” *medRxiv*, Aug. 2025, preprint, doi: [10.1101/2025.08.02.25332538](https://doi.org/10.1101/2025.08.02.25332538).
2. S. Koldijk, M. Sappelli, S. Verberne, M. A. Neerincx, and W. Kraaij, “The SWELL knowledge work dataset for stress and user modeling research,” in *Proc. 16th Int. Conf. Multimodal Interaction (ICMI ’14)*, Istanbul, Turkey, 2014, pp. 291–298, doi: [10.1145/2663204.2663257](https://doi.org/10.1145/2663204.2663257).
3. J. Brooke, “SUS: A ‘quick and dirty’ usability scale,” in *Usability Evaluation in Industry*, P. W. Jordan, B. Thomas, B. A. Weerdmeester, and A. L. McClelland, Eds. London, U.K.: Taylor & Francis, 1996.
4. S. Unni, S. S. Gowda, and A. F. Smeaton, “An investigation into keystroke dynamics and heart rate variability as indicators of stress,” 2021, arXiv:2111.09243. [Online]. Available: <https://arxiv.org/abs/2111.09243>
5. K. Lee, T. C. Lee, M. Yefimova, S. Kumar, F. Puga, A. Azuero, A. Kamal, M. A. Bakitas, A. A. Wright, G. Demiris, C. S. Ritchie, C. E. Z. Pickering, and J. N. Dionne-Odom, “Using digital phenotyping to understand health-related outcomes: A scoping review,” *Int. J. Med. Inform.*, vol. 174, Art. no. 105061, Jun. 2023, doi: [10.1016/j.ijmedinf.2023.105061](https://doi.org/10.1016/j.ijmedinf.2023.105061).
