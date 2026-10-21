Requirements Speci cation 

BOND 

An Intelligent Service for Preventing Professional Burnout and Optimizing Employee Workload Based on Analysis of Computer Work Patterns 

Diploma Project 

Astana IT University 

October 2026 

Issue BURN-9 

Team Baktiyar Kuanysh, Yernur Syrlibayev 

Supervisor Nursultan Khaimuldin Gazizovich, Senior Lecturer 

1\. Purpose and scope 

This document turns the problem statement, the literature review, the comparison of existing systems and the user interviews into testable requirements. BOND estimates signs of cognitive fatigue from how a person uses the computer, never from what they do, and compares each person only with their own baseline. It reports indicators, not a medical diagnosis \[1, 2\]. 

Out of scope: medical diagnosis, screenshots, screen or webcam recording, keylogging, reading mes sages, real Jira/Linear/HRIS/Slack integrations, mobile apps and production-scale deployment. 

2\. Inputs 

Each requirement names its source: SUP (project proposal and supervisor brief), \[n\] (reference list), ES (comparison of existing systems) or INT-n (interview  nding, Section 2.2). 

2.1. Key points from the literature and existing systems 

 Keyboard features (dwell,  ight, delete-key rate) and mouse speed and direction changes are the core signals \[3, 4, 5, 7, 9\]. Mouse curvature and window switching have weaker or indirect evidence \[10, 11\]. 

 Personal models work better than one model for everyone \[6\], so each user has their own baseline (FR-11). 

 Accuracy is moderate in the lab and low in the  eld \[4, 5, 6\]. No accuracy target is set; BOND is compared with a rule-based detector instead (NFR-19). 

 Self-reports are the usual reference \[12\]; BOND uses them only for evaluation. Real typing comes in bursts \[8\], so windows with too little data are skipped (FR-10). 

 Viva Insights requires groups of at least  ve people \[15\] (FR-22) and  ags regular after-hours work \[16\] (FR-08). ActivityWatch keeps all data on the device \[17\] (FR-16). Time Doctor lets managers see employee reports and screenshots \[18\]; BOND does not (FR-23). 

 Privacy requirements follow the GDPR principles \[13\] and the Kazakhstan personal data law \[14\] (NFR-24, NFR-25). 

1  
2.2. Interview  ndings 

Four interviews (two developers, two educators). P2 and P3 gave almost the same answers to several questions and count as one source there. INT-12 and INT-13 have one source and are assumptions. 

Code Finding Interviews 

INT-1 Tiredness is noticed late, by feeling. Nobody tracks it. P1 P4 INT-2 First signs are re-reading, small mistakes and slow simple tasks. P1, P2, P3 INT-3 Energy peaks at di erent times for di erent people. P1 P4 INT-4 Much work has little input: reading, calls, teaching. P1, P2, P4 INT-5 Screenshots and being judged feel like control. P1, P2, P4 INT-6 Data should stay on the device; a company server is a reason to refuse. P1, P2/P3, P4 INT-7 Managers, HR and outside companies must not see personal data. P1, P2/P3, P4 INT-8 Pause and full deletion without asking anyone. P1, P4 INT-9 Use must be voluntary. P1, P2/P3, P4 INT-10 Advice must be quiet and must not interrupt calls, classes or focus. P1, P2/P3, P4 INT-11 People stop if advice is wrong, the computer slows down or data use is unclear. P1, P2/P3, P4 INT-12 Small anonymous groups can reveal a person (assumption). P1 INT-13 Task hints are followed only after they prove right (assumption). P2/P3 INT-14 A plain explanation matters more than open source code. P1, P4 

3\. Roles 

Role Can see Cannot see 

Employee All of their own data, indicators, alerts and task suggestions 

Team lead / Manager Team aggregates for groups of 5 or more active users 

HR / Administrator Department and organisation trends for groups of 5 or more 

4\. Functional requirements   
Anyone else's data Any one person's data Any one person's data 

MoSCoW priorities: Must (needed for the prototype), Should (planned), Could (if time allows). Numeric defaults (5-minute window, 5-minute break, 90-minute session, group of 5, 2 alerts per day) are design values kept in con guration  les. 

ID Requirement Priority Source Signal collection (desktop agent)   
FR-01 The agent records the time of each key press and release. Each key is stored only as correction (Backspace, Delete) or other. Key codes and typed characters are never stored. 

FR-02 The agent measures input intensity for each 5-minute win dow: keystrokes per minute, mouse events per minute and active minutes. 

2  
Must SUP; \[3, 4, 5\]; INT-2 Must SUP   
ID Requirement Priority Source 

FR-03 The agent computes typing features for each window: mean and variance of dwell time and  ight time, and the correction rate. 

FR-04 The agent computes mouse speed and the number of direc tion changes for each window. 

FR-05 The agent counts switches between active windows in each window. 

FR-06 The agent  nds the category of the active application on the device (Development, Communication, Documents, Browser, Meetings, Other) from the process name. Only the time per category is stored or sent; process names, window titles and URLs never are. The user can edit the mapping, exclude applications or turn this signal o . 

FR-07 The agent detects work sessions and breaks. A break is at least 5 minutes without input. Each day it records the number and length of sessions and breaks. 

FR-08 The agent measures after-hours work: active minutes out side the working hours and days set by the user. 

FR-09 Every 5 minutes the agent turns raw events into aggregated features and removes the raw events. Only the aggregated batch is kept or sent. 

FR-10 A window with less than 30 active seconds is marked insuf-  cient data and is not used for scoring. 

Processing and risk scoring 

FR-11 The system builds a personal baseline (mean and standard deviation of each feature) from the user's  rst 5 working days. After that, it updates the baseline over the last 4 weeks. 

FR-12 For each window the system computes a Z-score of each feature against the user's own baseline. Users are never compared with each other. 

FR-13 Each day the system gives a fatigue-risk indicator (low, medium, high) from transparent rules over the Z-scores and the workload signals (sessions, breaks, after-hours minutes). The rules are kept in one con guration  le. 

FR-14 The system tells a deep focus pattern (steady typing, few switches, long session) apart from a fatigue pattern (more corrections, slower typing, more switches). 

FR-15 A supervised model (LightGBM or scikit-learn) can support the rules. The training labels (synthetic or volunteer self reports) are documented. The model is used only if it is better than the rule-based detector (NFR-19). 

FR-16 Local-only mode: the baseline, Z-scores and indicator are computed on the device, and only anonymous team statistics are sent to the server. 

Employee dashboard 

FR-17 The employee sees their own risk indicator for today and as a 7-day and 30-day trend. 

FR-18 The employee sees their work rest balance: sessions, breaks, after-hours minutes and time per app category. 

Task reordering 

3  
Must SUP; \[3, 4, 5, 7\]; INT-2 

Should SUP; \[9, 4, 5\] 

Must SUP; indirect evidence \[11\] 

Should SUP; INT-6 

Must SUP; INT-10 

Must SUP; ES \[16\]; INT notes P1, P4 

Must SUP; \[13\]; INT-6 Must \[8\]; INT-4 

Must SUP; \[6, 7, 8\]; INT-3 

Must SUP; \[6\]; INT-3 Must SUP; \[1, 6\]; INT-1 

Must SUP 

Should SUP; \[5, 6\] 

Should INT-6; ES \[17\] 

Must SUP; INT-1 

Must SUP   
ID Requirement Priority Source 

FR-19 The task service reads tasks from the mock Jira/Linear client and suggests an order: demanding tasks in the user's own high-focus hours, routine tasks in lower-energy hours. 

FR-20 Task suggestions are advice only. The system never changes tasks in the tracker by itself, and each suggestion shows its reason. 

Team view for managers and HR 

FR-21 A manager sees only team aggregates: number of people at each risk level, average after-hours minutes and the team trend. No names or personal values are shown. 

FR-22 Team or department data is shown only for groups with at least 5 active users on that day. Smaller groups are hidden. FR-23 No screen or API endpoint lets a manager, HR or an ad ministrator see one person's data. 

FR-24 HR sees department and organisation trends (share of peo ple at each risk level over time), with the same group-size rule. 

FR-25 An employee can choose not to be counted in team aggre gates. 

Alerts and recommendations 

FR-26 The employee gets a short daily summary at a time they choose (default 18:00). 

FR-27 After a continuous session of 90 minutes the tray icon changes to suggest a break. Pop-up messages are o  by default. 

FR-28 The user can turn on do not disturb from the tray. While it is on, no noti cation is shown. 

FR-29 The user can snooze an alert and set a daily alert limit (default 2). A dismissed alert does not come back for the same episode. 

FR-30 Each alert and risk level states its reason: the 1 3 signals that changed most, and by how much, in plain words. 

Privacy settings and data deletion 

FR-31 Before any data is collected, the user sees a consent screen that lists what is collected and who can see it. Nothing is collected until the user agrees. 

FR-32 The user can pause and resume collection from the tray: for 30 minutes, until tomorrow, or until resumed. 

FR-33 The user can delete all their data. This removes local data and every server record linked to the user. 

FR-34 The user can withdraw consent at any time. Collection stops at once and deletion is o ered. 

FR-35 A What BOND collects screen explains the data in plain words and shows the last batch that was sent. 

Export 

FR-36 The employee can export all their own data (features, indi cators, settings) as CSV and JSON. 

4  
Must SUP; INT-3 

Must INT-13 

Must SUP; INT-7 

Must ES \[15\]; INT-12 Must SUP; ES \[18\]; INT-7 Should SUP 

Should INT-9 

Must INT-10 

Should INT-10 

Must INT-10 

Must INT-10, INT-11 Must \[5\]; INT-11 

Must \[13, 14\]; INT-9 

Must SUP; INT-8 

Must SUP; \[13, 14\]; INT-8 Must \[13, 14\] 

Should INT-14 

Must \[13, 14\]; SUP   
5\. Non-functional requirements 

Measured on the reference machine: 4-core CPU, 8 GB RAM, Windows 11 or macOS 13+. 

ID Requirement Priority Source Privacy   
NFR-01 Typed text is never stored or sent. Must SUP; \[13\]; INT-5 

NFR-02 No screenshots, screen or webcam recording, window titles, URLs or window content are captured. 

NFR-03 Only aggregated features leave the device. Every batch matches the published batch schema, which has no  eld for single events. 

NFR-04 Telemetry is stored under a pseudonymous user ID. Names and e-mail addresses are kept only in the gateway's account schema. 

NFR-05 Aggregated data is deleted automatically after 90 days. An administrator can make this period shorter. 

Performance 

NFR-06 Agent CPU use is at most 2 % of one core on average over an 8-hour work day.   
Must SUP; INT-5 Must SUP; \[13\]; INT-6 

Should \[13\] 

Should \[13\] 

Must SUP; INT-11 

NFR-07 Agent memory use (RSS) is at most 100 MB. Must SUP; INT-11 

NFR-08 A batch is processed and visible on the dashboard within 60 seconds of arrival (95th percentile). 

Reliability 

NFR-09 If the agent crashes, it restarts within 30 seconds. A crash never blocks the keyboard or mouse. 

NFR-10 No batch is lost or counted twice: batches have unique IDs, the agent keeps up to 7 days o ine, and the server ignores duplicates. 

Security 

NFR-11 All tra c between agent, dashboard and gateway uses TLS 1.2 or newer. 

NFR-12 Every API call needs a JWT (access token valid for at most 15 minutes), and the gateway checks the role for every end point.   
Must SUP 

Must INT-11 Should SUP 

Must \[13\] Must SUP 

NFR-13 Passwords are stored only as bcrypt or Argon2 hashes. Must \[13\] Usability   
NFR-14 Pause, resume and delete my data are each reachable in at most 2 clicks from the tray icon.   
Must INT-8 

NFR-15 On average a user gets at most 2 alerts per day. Must SUP; INT-10 Explainability and wording   
NFR-16 Every alert and risk level comes with a reason (FR-30). Must \[5\]; INT-11 

NFR-17 Scoring is deterministic: the same data and rule  le always give the same result. 

NFR-18 The interface never uses medical words such as diagnosis, burnout detected or depression. It speaks of indicators and risk. 

Detection quality 

5  
Must SUP 

Must SUP; \[1, 2\]   
ID Requirement Priority Source 

NFR-19 Detection quality is measured on synthetic data with known episodes and on volunteer data with optional self-reports. Precision, recall and F1 are reported for BOND and for a rule-based detector on the same data. 

NFR-20 The window length is checked: 5, 10 and 15-minute windows are compared for the share of insu cient data windows and for detection quality. 

Compatibility and deployment 

NFR-21 The agent runs on Windows 10/11 and macOS 13 or newer. Linux support is optional. 

NFR-22 The dashboard works in current Chrome, Firefox, Edge and Safari. 

NFR-23 The backend starts with one docker compose up com mand. 

Compliance with personal data law 

NFR-24 The design follows the GDPR Article 5 principles: lawful ness and transparency, purpose limitation, data minimisa tion, accuracy, storage limitation, integrity and con dential ity. 

NFR-25 The system meets the consent, purpose, access and dele tion rules of the Kazakhstan Law on Personal Data and their Protection. Article references are added after the legal analysis planned in the literature review. 

6\. Acceptance criteria for Must requirements ID Acceptance criterion 

Must SUP; \[6, 12\] Should \[8\] 

Must SUP 

Should SUP 

Must SUP 

Must \[13\] 

Must \[14\] 

FR-01 Given the agent is running, when the user types secret-123 and the next batch is built, then the local store and the batch contain only timings and the two key classes, and no character of the string can be found in them. 

FR-02 Given a script that sends 300 key presses and 600 mouse moves in one window, when the window closes, then the batch shows 60 keystrokes/min and 120 mouse events/min (*±*2 %). FR-03 Given scripted input with dwell 100 ms,  ight 200 ms and 10 % corrections, when the window closes, then the batch reports these values within *±*5 ms and *±*1 percentage point. FR-05 Given a script that changes the active window 12 times in one window, when the window closes, then the batch shows 12 switches. 

FR-07 Given 50 min of input, 10 min without input and 30 min of input, when the day summary is built, then it shows 2 sessions (50 and 30 min) and 1 break (10 min). 

FR-08 Given working hours 09:00 18:00, Mon Fri, when the user is active 20 min at 22:00 on Tuesday and 30 min on Saturday, then the day summaries show 20 and 30 after-hours minutes. FR-09 Given the agent has run for 1 hour, when the local store and a memory dump are inspected, then no raw event older than the current window exists. 

FR-10 Given a window with 10 seconds of input, when it is scored, then it is marked insu cient data and the risk indicator does not change. 

FR-11 Given a new user, when fewer than 5 working days of data exist, then the dashboard shows calibrating and no risk level; when the 5th day is complete, then every feature has a baseline. FR-12 Given a baseline  ight time of 200 *±* 20 ms, when a window has a mean  ight time of 240 ms, then its Z-score is 2.0. 

6  
ID Acceptance criterion 

FR-13 Given the rule  le and a  xed test day, when the indicator is computed, then it equals the level worked out by hand from the rules. 

FR-14 Given a synthetic week with one injected focus episode and one injected fatigue episode, when it is scored, then the  rst is labelled focus and the second fatigue. 

FR-17 Given a user with 30 days of data, when they open the dashboard, then they see today's level and both trends, and days with insu cient data are marked. 

FR-18 Given the test day of FR-07 and FR-08, when the user opens the dashboard, then the values shown equal the day summary. 

FR-19 Given two demanding and two routine tasks and a high-focus interval of 10:00 12:00, when the suggestion is built, then both demanding tasks are placed in 10:00 12:00. 

FR-20 Given a day of suggestions, when the mock client log is checked, then it contains no write calls, and every suggestion has a reason text. 

FR-21 Given a team of 6 active users, when the manager opens the team view, then it shows counts and averages only, and the API response contains no user IDs. 

FR-22 Given a team with 4 active users today, when the manager opens the team view, then it says not enough people to show data and the API returns no values. 

FR-23 Given a manager or admin token, when any personal endpoint (metrics, timeline, batches) is called for another user, then the gateway returns 403\. 

FR-26 Given a summary time of 18:00, when 18:00 comes on a work day with data, then exactly one summary is shown. 

FR-28 Given do not disturb is on, when an alert condition happens, then nothing is shown and the alert is added to the next daily summary. 

FR-29 Given a limit of 2, when 3 alert conditions happen in one day, then only 2 alerts are shown; when an alert is dismissed, then it does not return until a new episode starts. 

FR-30 Given any alert, when it is shown, then it names at least one signal and its change, for example corrections \+45 % compared with your usual level. 

FR-31 Given a fresh install, when the user has not agreed, then no events are captured and no batch is created or sent. 

FR-32 Given collection is running, when the user picks pause 30 min, then no events are captured for 30 minutes and capture then restarts by itself. 

FR-33 Given a user with 30 days of data, when they con rm delete my data, then within 24 hours the local store is empty, no rows for the user remain in any service schema, and the user sees a con rmation. 

FR-34 Given collection is running, when the user withdraws consent, then capture stops within 5 seconds and the delete dialog opens. 

FR-36 Given a user with data, when they press export, then they get CSV and JSON  les with every stored record for that user and nothing about other users. 

ID Acceptance criterion 

NFR-01 Type a known 1,000-character text, then capture all network tra c and the local store for 1 hour: 0 matches of any 4-character part of the text. 

NFR-02 Code review  nds no screen-capture, camera or window-title API calls; 1 hour of captured tra c contains 0 titles or URLs. 

NFR-03 100 % of batches captured during a 1-hour run pass schema validation. 

NFR-06 Run the agent 8 hours with normal use on the reference machine and log CPU every 10 s: mean *≤* 2 %. 

NFR-07 In the same 8-hour run, maximum RSS *≤* 100 MB. 

NFR-08 Send 1,000 batches in the Docker Compose setup and measure arrival-to-dashboard time: 95th percentile *≤* 60 s. 

NFR-09 Kill the agent process 10 times: it restarts within 30 s each time and input keeps working. 7  
ID Acceptance criterion 

NFR-11 A TLS scan of the gateway  nds no protocol older than TLS 1.2; plain HTTP is refused or redirected. NFR-12 An automated test of 100 % of endpoints: no token gives 401, a wrong role gives 403\. NFR-13 The account table has no plain-text password; a test account's stored value is a valid bcrypt or Argon2 hash. 

NFR-14 Count clicks in the built application: *≤* 2 for each action. 

NFR-15 Over the volunteer evaluation period, the mean number of alerts per user per day is *≤* 2\. NFR-16 Generate 50 alerts from test data: each names at least one signal and its change. NFR-17 Score the same test week 3 times: the results are identical. 

NFR-18 A search of all interface strings for the list of banned words returns 0 matches. NFR-19 The evaluation report has precision, recall and F1 for both detectors on both data sets. NFR-21 The acceptance tests of FR-01 to FR-10 pass on Windows 11 and on macOS 13 or newer. NFR-23 On a clean machine with Docker, all services reach a healthy state within 5 minutes. NFR-24 A checklist maps each of the six principles to at least one requirement in this document, and the tests of those requirements pass. 

NFR-25 The tests of FR-31 (consent), FR-34 (withdrawal), FR-36 (access) and FR-33 (deletion) pass. 

Totals: functional 36 (28 Must, 8 Should, 0 Could); non-functional 25 (20 Must, 5 Should, 0 Could). Won't: real Jira/Linear/HRIS/Slack integrations, mobile apps, production-scale deployment, medical diagnosis, any per-person view for managers or HR. 

7\. Traceability 

7.1. Use cases (BURN-11) 

Use case Actor Requirements 

UC-01 Give or withdraw consent Employee FR-31, FR-34, NFR-25 UC-02 Pause or resume collection Employee FR-32, NFR-14 UC-03 Delete my data Employee FR-33, NFR-14, NFR-25 UC-04 View my dashboard Employee FR-17, FR-18 

UC-05 Get daily summary and alerts Employee FR-26 FR-30, NFR-15, NFR-16 UC-06 Change settings Employee FR-06, FR-08, FR-28, FR-29 UC-07 Export my data Employee FR-36 

UC-08 View task suggestions Employee FR-19, FR-20 

UC-09 View team overview Team lead / Manager FR-21 FR-23 

UC-10 View organisation trends HR / Administrator FR-22 FR-24 

UC-11 Send aggregated batch Desktop agent (system) FR-01 FR-10, NFR-01 NFR-03 

UC-12 Compute baseline and risk Telemetry and ML ser vices 

7.2. Technology decisions (BURN-7)   
FR-11 FR-16, NFR-17, NFR-19 

Decision Requirements 

Desktop agent: Python 3.11+, pynput, pystray, httpx, PyInstaller 

8  
FR-01 FR-10, NFR-06, NFR-07, NFR-09, NFR 21   
Decision Requirements 

API gateway: Go (Gin), JWT, RBAC, WebSockets FR-23, NFR-11, NFR-12 Messaging: NATS JetStream NFR-08, NFR-10 

Telemetry service: Go (pgx), PostgreSQL, one schema per service 

ML service: Python, FastAPI, gRPC, scikit-learn, Light GBM   
FR-11, FR-12, FR-33, NFR-04, NFR-05 FR-13 FR-16, NFR-17, NFR-19 

Task service: Go, mock Jira/Linear client FR-19, FR-20 

Web dashboard: React 18, TypeScript FR-17, FR-18, FR-21 FR-24, FR-36, NFR-22 Deployment: Docker Compose NFR-23 

References 

\[1\] World Health Organization,  QD85 Burnout,  in International Classi cation of Diseases, 11th Revision (ICD-11). \[Online\]. Available: https\://icd.who.int/browse/2024-01/mms/en\#12918 0281 

\[2\] C. Maslach and M. P. Leiter,  Understanding the burnout experience: Recent research and its implications for psychiatry,  World Psychiatry, vol. 15, no. 2, pp. 103 111, 2016, doi: 10.1002/wps.20311. 

\[3\] L. M. Vizer, L. Zhou, and A. Sears,  Automated stress detection using keystroke and linguistic features: An exploratory study,  Int. J. Hum.-Comput. Stud., vol. 67, no. 10, pp. 870 886, Oct. 2009, doi: 10.1016/j.ijhcs.2009.07.005. 

\[4\] L. Pepa, A. Sabatelli, L. Ciabattoni, A. Monteriù, F. Lamberti, and L. Morra,  Stress detection in computer users from keyboard and mouse dynamics,  IEEE Trans. Consum. Electron., vol. 67, no. 1, pp. 12 19, 2021, doi: 10.1109/TCE.2020.3045228. 

\[5\] M. Naegelin, R. P. Weibel, J. I. Kerr, V. R. Schinazi, R. La Marca, F. von Wangenheim, C. Hoelscher, and A. Ferrario,  An interpretable machine learning approach to multimodal stress detection in a simulated o ce environment,  J. Biomed. Inform., vol. 139, Art. no. 104299, Mar. 2023, doi: 10.1016/j.jbi.2023.104299. 

\[6\] M. Naegelin, R. P. Weibel, J. I. Kerr, F. von Wangenheim, V. R. Schinazi, R. La Marca, C. Hoelscher, U. M. Nater, and A. Ferrario,  One does not  t all: Detecting work-related stress from mouse, keyboard, and cardiac data in the  eld,  medRxiv, Aug. 2025, preprint, doi: 10.1101/2025.08.02.25332538. 

\[7\] S. Natnithikarat, S. Lamyai, P. Leelaarporn, N. Kunaseth, P. Autthasan, T. Wisutthisen, and T. Wilaiprasitporn,  Drowsiness detection for o ce-based workload with mouse and keyboard data,  2019, arXiv:1909.04580. \[Online\]. Available: https\://arxiv.org/abs/1909.04580 

\[8\] S. Unni, S. S. Gowda, and A. F. Smeaton,  An investigation into keystroke dynamics and heart rate variability as indicators of stress,  2021, arXiv:2111.09243. \[Online\]. Available: https\://ar xiv.org/abs/2111.09243 

\[9\] M. Grimes and J. Valacich,  Mind over mouse: The e ect of cognitive load on mouse movement behavior,  in Proc. Int. Conf. Inf. Syst. (ICIS), 2015\. \[Online\]. Available: https\://aisel.aisn et.org/icis2015/proceedings/HCI/9 

\[10\] G.-E. Cha and B.-C. Min,  Correlation between unconscious mouse actions and human cognitive workload,  in Proc. CHI Conf. Human Factors Comput. Syst. Extended Abstracts (CHI EA '22), New Orleans, LA, USA, 2022, doi: 10.1145/3491101.3519658. 

9  
\[11\] G. Mark, D. Gudith, and U. Klocke,  The cost of interrupted work: More speed and stress,  in Proc. SIGCHI Conf. Human Factors Comput. Syst. (CHI '08), Florence, Italy, 2008, pp. 107 110, doi: 10.1145/1357054.1357072. 

\[12\] K. Lee, T. C. Lee, M. Ye mova, S. Kumar, F. Puga, A. Azuero, A. Kamal, M. A. Bakitas, A. A. Wright, G. Demiris, C. S. Ritchie, C. E. Z. Pickering, and J. N. Dionne-Odom,  Using digital phenotyping to understand health-related outcomes: A scoping review,  Int. J. Med. Inform., vol. 174, Art. no. 105061, Jun. 2023, doi: 10.1016/j.ijmedinf.2023.105061. 

\[13\] European Parliament and Council of the European Union,  Regulation (EU) 2016/679 of 27 April 2016 on the protection of natural persons with regard to the processing of personal data and on the free movement of such data (General Data Protection Regulation),  O . J. Eur. Union, May 4, 2016\. \[Online\]. Available: https\://eur-lex.europa.eu/eli/reg/2016/679/oj/eng 

\[14\] Republic of Kazakhstan,  On Personal Data and their Protection,  Law No. 94-V, May 21, 2013\. \[Online\]. Available: https\://adilet.zan.kz/eng/docs/Z1300000094 

\[15\] Microsoft,  Customize Viva Insights privacy settings,  Microsoft Learn. \[Online\]. Available: https: //learn.microsoft.com/en-us/viva/insights/advanced/setup-maint/privacy-settings (accessed Oct. 23, 2026). 

\[16\] Microsoft,  Microsoft Viva Insights,  Microsoft Workplace Insights. \[Online\]. Available: https: //workplaceinsights.microsoft.com/?p=1953 (accessed Oct. 23, 2026). 

\[17\] ActivityWatch,  Privacy policy,  ActivityWatch Documentation. \[Online\]. Available: https\://do cs.activitywatch.net/en/latest/privacy.html (accessed Oct. 23, 2026). 

\[18\] Time Doctor,  Employee privacy and safety concerns for Time Doctor users,  Time Doctor Help Center. \[Online\]. Available: https\://help.timedoctor.com/article/102-employee-privacy \-and-safety-concerns-for-time-doctor-users (accessed Oct. 23, 2026). 

10