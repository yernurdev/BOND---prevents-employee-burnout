# BOND: Project Management

This document lists the project risks, the dependencies between tasks and components, the milestones and the weekly plan of the course.

- YouTrack project: [BURN board](https://yakarta.youtrack.cloud/agiles/177-26/current)
- Repository: [github.com/yernurdev/BOND---prevents-employee-burnout](https://github.com/yernurdev/BOND---prevents-employee-burnout)

## 1. Team and way of working

| Member | Area | Owns |
| :--- | :--- | :--- |
| Baktiyar Kuanysh (BK) | Backend, systems and ML | Go backend, PostgreSQL, ML Service, evaluation |
| Yernur Syrlibayev (YS) | Frontend, desktop agent and product | Desktop agent, web dashboard, UX, user research, requirements |

- Every work item is a YouTrack task `BURN-n` with an owner, expected result, acceptance criteria and deadline.
- Branch per task: `research/BURN-n-short-name` or `feature/BURN-n-short-name`. Commit messages start with `BURN-n:`.
- Changes reach `main` only through a pull request that references the task and says how the work was checked.
- Each submitted stage gets a Git tag (`pa1`, `pa2`, ...). Tags are not moved after submission.
- Short team sync once a week; supervisor feedback is recorded in the related pull request or task.

## 2. Milestones

Course weeks follow the syllabus of CP 2026. Dates are our reading of the calendar; the deadlines in Moodle decide.

| Week | Dates | What we hand in |
|---|---|---|
| 1–2 | 7 – 20 Dec | PA1 |
| 3 | 21 – 27 Dec | SRS and risk register |
| 4 | 28 Dec – 3 Jan | PA2. MVP: consent, typing, server, screen |
| 5 | 4 – 10 Jan | MTR demo and progress report |
| 6 | 11 – 17 Jan | PA3: tagged release. Pilot starts |
| 7 | 18 – 24 Jan | Test report and issue log |
| 8 | 25 – 31 Jan | PA4: testing and evaluation report |
| 9 | 1 – 7 Feb | Draft of the final package |
| 10 | 8 – 14 Feb | ETR: complete package |

The diploma milestones (Pre-defense 2, final pre-defense, defense) are set by the department and are not published yet. The October documents were written before this course started; they are prior work.

## 3. Risk register

Exposure = probability × (lost hours × 1,875 KZT + cash). The hourly price is the median junior salary of 300,000 KZT a month ([Taylor.kz](https://taylor.kz/salaries), checked 25 December 2026) divided by 160 hours. 99 USD is 46,600 KZT at the National Bank rate of 470.41 on 15 December 2026. Probabilities, hours and the price of a laptop repair (150,000 KZT) are our own judgement. Impact is High from 16 hours or 100,000 KZT, Medium from 10 hours or with any cash cost, Low below that.

| ID | Risk | Probability | Impact | Hours | Cash, KZT | Exposure, KZT | Owner | Response |
|---|---|---|---|---|---|---|---|---|
| R1 | No labelled data on real fatigue | 60% | Medium | 12 | – | 13,500 | Baktiyar | Reduce: Z-scores need no labels; generated data, SWELL-KW and a daily question in the pilot |
| R2 | Server location breaks the data storage rules | 40% | Medium | 12 | – | 9,000 | Yernur | Avoid: no real data on our laptop; pilot data stays with each person; ask the supervisor by week 5 |
| R3 | macOS permissions or input hooks do not work as expected | 40% | Medium | 10 | – | 7,500 | Yernur | Reduce: capture is written; test it on both systems in week 4 |
| R4 | Detection is no better than simple rules on real people | 60% | Medium | 10 | – | 11,250 | Baktiyar | Accept: report the result; keep the wording careful |
| R5 | Too much work for two people | 50% | High | 24 | – | 22,500 | Both | Avoid: no Should items in the plan; cut list in the plan |
| R6 | Exams, holidays and other courses take the time | 50% | High | 16 | – | 15,000 | Both | Reduce: tasks under one week; share exam dates in advance |
| R7 | Supervisor feedback comes late | 40% | Low | 8 | – | 6,000 | Yernur | Reduce: a fixed list of questions every week |
| R8 | Agent uses more than 100 MB of memory | 30% | High | 16 | – | 9,000 | Yernur | Reduce: one-hour test in week 5; Go agent as the fallback |
| R9 | Go and Python parts do not fit together | 30% | Low | 8 | – | 4,500 | Baktiyar | Reduce: one shared batch schema with tests in both languages |
| R10 | MVP is not ready for the midterm | 40% | Medium | 14 | – | 10,500 | Both | Reduce: one Go service (ADR-004); fallback demo in replay mode |
| R11 | Few volunteers, or they skip the daily question | 50% | Low | 8 | – | 7,500 | Yernur | Reduce: ask 10 people for 5 places; one question a day |
| R12 | macOS agent must be signed for testers | 30% | Medium | 2 | 46,600 | 15,105 | Yernur | Accept: testers allow the app by hand; pay only if this fails |
| R13 | A laptop breaks before the demo | 10% | High | 8 | 150,000 | 16,500 | Both | Transfer: code in GitHub; the demo runs on either laptop |

Total exposure: 147,855 KZT, that is 63 expected hours and 28,980 KZT of cash. The register is reviewed in weeks 5 and 8.

## 4. Dependencies

### 4.1 Between components

| Component | Depends on | Why |
| :--- | :--- | :--- |
| Desktop agent upload | Batch schema and gateway endpoint | The agent must send exactly the agreed fields |
| Telemetry part | PostgreSQL schema, batch schema | Reads the saved batches and serves data to the dashboard |
| ML Service | Daily feature format from Telemetry, synthetic data | Its input is the daily features; rules are tuned on synthetic data |
| Task Service | Focus intervals from Telemetry, mock tracker | Places demanding tasks in the user's own focus hours |
| Web dashboard | REST API contract of the gateway | Pages show what the API returns; a mock API is used until the gateway is ready |
| Team view | Team aggregates with the group-of-5 rule | No team data can be shown before this rule works |
| Evaluation | Working pipeline, synthetic data, rule-based baseline | All metrics compare BOND with the baseline on the same data |

### 4.2 Critical path

Docker Compose → tables → batches → daily summary → employee screen (MVP) → baseline → daily level → evaluation → PA4. Most of it is Baktiyar's work, so Yernur takes the team view and the tests if it slips.

The dependencies of each task are in Section 5.

## 5. Weekly plan, weeks 4–10

**Capacity.** The syllabus gives each student 10 hours of independent work and 3 hours of practice a week; the 2 lecture hours are not project time. That is 13 hours each, 26 hours a week for two, and 156 hours in weeks 5–10. The plan needs 148 hours there, so the reserve is 8 hours. Week 4 needs 36 hours, about 10 more than normal: the MVP and PA2 fall in the same week.

**Estimates.** O, M and P are the optimistic, most likely and pessimistic hours; expected = (O + 4M + P) / 6. Shared tasks are split in half.

| Week | Baktiyar, h | Yernur, h | Together, h |
|---|---|---|---|
| 4 | 18.7 | 17.7 | 36.3 |
| 5 | 12.5 | 12.8 | 25.3 |
| 6 | 12.9 | 12.9 | 25.8 |
| 7 | 12.7 | 12.5 | 25.2 |
| 8 | 11.8 | 12.7 | 24.5 |
| 9 | 12.0 | 12.8 | 24.8 |
| 10 | 11.2 | 11.2 | 22.5 |

**Done before week 4:** config (BURN-17, Baktiyar), repository structure (BURN-18, Yernur), batch schema (BURN-19, Baktiyar), agent skeleton, input capture and 5-minute features (BURN-29, 30, 31, Yernur).

Tasks marked *new* still have to be created in YouTrack.

### Week 4 (28 Dec – 3 Jan): PA2. MVP: consent, typing, server, screen

| Task | Owner | O | M | P | Expected, h | YouTrack | Requirement or test | Depends on |
|---|---|---|---|---|---|---|---|---|
| Docker Compose with PostgreSQL | Baktiyar | 1 | 2 | 3 | 2.0 | BURN-21 | NFR-23 | – |
| Database tables | Baktiyar | 1 | 2 | 3 | 2.0 | BURN-22 | NFR-04 | BURN-21 |
| Backend skeleton (one Go service) | Baktiyar | 1 | 2 | 3 | 2.0 | BURN-23 | NFR-23 | BURN-21 |
| Login for test accounts | Baktiyar | 1 | 2 | 4 | 2.2 | BURN-24 | NFR-12 | BURN-22, 23 |
| Receive, check and save batches | Baktiyar | 3 | 4 | 7 | 4.3 | BURN-25, 26 | NFR-03, NFR-10 | BURN-24 |
| Daily summary endpoint | Baktiyar | 1 | 2 | 3 | 2.0 | BURN-27 | FR-11, FR-17 | BURN-26 |
| Consent check in the agent | Yernur | 1 | 2 | 3 | 2.0 | BURN-34 | FR-31 | BURN-30 |
| Send batches from the agent | Yernur | 1 | 2 | 4 | 2.2 | BURN-33 | FR-09 | BURN-25 |
| Dashboard skeleton and login page | Yernur | 2 | 3 | 5 | 3.2 | BURN-36, 37 | FR-17 | BURN-24 |
| Employee screen, first version | Yernur | 2 | 4 | 6 | 4.0 | BURN-38 | FR-17 | BURN-27 |
| One-command demo | Yernur | 1 | 2 | 4 | 2.2 | BURN-39 | NFR-23 | BURN-38 |
| PA2 package and repository | Both | 6 | 8 | 12 | 8.3 | new | – | – |

### Week 5 (4 – 10 Jan): MTR demo and progress report

| Task | Owner | O | M | P | Expected, h | YouTrack | Requirement or test | Depends on |
|---|---|---|---|---|---|---|---|---|
| Baseline and Z-score in the backend | Baktiyar | 2 | 4 | 7 | 4.2 | BURN-40 | FR-11, FR-12 | BURN-26, PoC |
| Daily level with reasons (ML Service) | Baktiyar | 4 | 6 | 9 | 6.2 | new | FR-13, FR-14, FR-30 | Baseline |
| CI: build, linters, tests | Yernur | 2 | 3 | 5 | 3.2 | BURN-28 | – | – |
| Pause and withdraw consent from the tray | Yernur | 2 | 3 | 5 | 3.2 | new | FR-32, FR-34 | BURN-34 |
| Agent installer for Windows and macOS, auto-restart | Yernur | 2 | 4 | 8 | 4.3 | new | NFR-09, NFR-21 | BURN-34 |
| One-question daily form for the pilot | Both | 1 | 1 | 2 | 1.2 | new | NFR-19 | – |
| MTR progress report: plan against actual | Both | 2 | 3 | 5 | 3.2 | new | – | – |

### Week 6 (11 – 17 Jan): PA3: tagged release. Pilot starts

| Task | Owner | O | M | P | Expected, h | YouTrack | Requirement or test | Depends on |
|---|---|---|---|---|---|---|---|---|
| Roles on every endpoint, refresh token | Baktiyar | 2 | 3 | 5 | 3.2 | new | FR-23, NFR-12, NFR-13 | BURN-24 |
| Delete and export own data | Baktiyar | 3 | 5 | 8 | 5.2 | new | FR-33, FR-36 | BURN-26 |
| Daily summary and alerts | Baktiyar | 2 | 4 | 6 | 4.0 | new | FR-26, NFR-15 | Daily level |
| Consent and trend screens | Yernur | 4 | 6 | 9 | 6.2 | new | FR-17, FR-31 | BURN-38 |
| Window switch counter | Yernur | 2 | 3 | 4 | 3.0 | BURN-32 | FR-05 | BURN-31 |
| Pilot start: 5–10 people | Yernur | 2 | 3 | 5 | 3.2 | new | NFR-19 | Installer, form |
| PA3 release: code review, tag | Both | 1 | 1 | 2 | 1.2 | new | – | All above |

### Week 7 (18 – 24 Jan): Test report and issue log

| Task | Owner | O | M | P | Expected, h | YouTrack | Requirement or test | Depends on |
|---|---|---|---|---|---|---|---|---|
| Integration tests | Baktiyar | 3 | 4 | 6 | 4.2 | new | IT-1 to IT-6 | PA3 |
| Security: dependency and code scans, OWASP check | Baktiyar | 2 | 3 | 5 | 3.2 | new | NFR-11 to NFR-13 | CI |
| Check the method on SWELL-KW | Baktiyar | 2 | 3 | 5 | 3.2 | new | NFR-19 | PoC |
| Team totals in the backend | Baktiyar | 1 | 2 | 4 | 2.2 | new | FR-21, FR-22 | Daily level |
| Sessions, breaks, late work | Yernur | 2 | 4 | 6 | 4.0 | new | FR-07, FR-08, FR-44 | BURN-31 |
| Team view | Yernur | 2 | 3 | 5 | 3.2 | new | FR-21, FR-22 | Team totals |
| End-to-end tests of the main use cases | Yernur | 1 | 2 | 4 | 2.2 | new | E2E-1 to E2E-6 | PA3 |
| Usability test with 5 people | Yernur | 2 | 3 | 5 | 3.2 | new | Table 5 | Screens |

### Week 8 (25 – 31 Jan): PA4: testing and evaluation report

| Task | Owner | O | M | P | Expected, h | YouTrack | Requirement or test | Depends on |
|---|---|---|---|---|---|---|---|---|
| Evaluation against the hours rules | Baktiyar | 4 | 5 | 8 | 5.3 | new | NFR-19 | SWELL-KW |
| Pilot results | Yernur | 3 | 4 | 6 | 4.2 | new | NFR-19 | Pilot start |
| Agent load: 8 hours on each system | Yernur | 1 | 2 | 3 | 2.0 | BURN-35 | NFR-06, NFR-07 | Installer |
| Privacy checks PR-1 to PR-9 | Both | 3 | 4 | 7 | 4.3 | new | NFR-01 to NFR-03 | PA3 |
| Fix the main defects | Both | 2 | 3 | 6 | 3.3 | new | – | Tests |
| PA4 report: results, cost, risks | Both | 4 | 5 | 8 | 5.3 | new | – | Evaluation |

### Week 9 (1 – 7 Feb): Draft of the final package

| Task | Owner | O | M | P | Expected, h | YouTrack | Requirement or test | Depends on |
|---|---|---|---|---|---|---|---|---|
| Task advice with a mock tracker | Baktiyar | 3 | 4 | 6 | 4.2 | new | FR-19, FR-20 | Daily level |
| Clean-computer deployment with TLS | Baktiyar | 2 | 3 | 5 | 3.2 | new | NFR-11, NFR-23 | PA3 |
| README and setup instructions | Yernur | 2 | 3 | 4 | 3.0 | new | NFR-23 | Deployment |
| Snooze and do not disturb | Yernur | 1 | 2 | 3 | 2.0 | new | FR-28, FR-29 | Alerts |
| Interviews: team lead and HR | Yernur | 2 | 3 | 5 | 3.2 | new | FR-21, FR-24 | – |
| Draft of the final report | Both | 7 | 9 | 13 | 9.3 | new | – | PA4 |

### Week 10 (8 – 14 Feb): ETR: complete package

| Task | Owner | O | M | P | Expected, h | YouTrack | Requirement or test | Depends on |
|---|---|---|---|---|---|---|---|---|
| Fixes after review | Both | 4 | 6 | 10 | 6.3 | new | – | Draft |
| Final package, contribution and AI statements | Both | 4 | 6 | 8 | 6.0 | new | – | Draft |
| Slides | Both | 3 | 4 | 6 | 4.2 | new | – | Draft |
| Two defence rehearsals | Both | 4 | 6 | 8 | 6.0 | new | – | Slides |

### Pilot

It starts in week 6 with the agent only. Summaries stay in a local file on each person's computer. Five working days build the baseline; the days of week 7 are scored for PA4.

### Cut list

If a week runs over, we drop in this order: task advice becomes a static example, the team view shows today's totals only, snooze moves out. gRPC, NATS, local-only mode, the heatmap, HR trends and LightGBM have no hours in this plan.
