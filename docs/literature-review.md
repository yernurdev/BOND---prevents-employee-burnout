# Literature Review

**BOND: An Intelligent Service for Preventing Professional Burnout and Optimizing Employee Workload Based on Analysis of Computer Work Patterns**

Diploma Project, Astana IT University
October 2026

## 1. Purpose and scope

This review supports the BOND project proposal. BOND is a client-server system with a desktop agent that collects passive interaction telemetry (key dwell time, flight time between keystrokes, error rate measured as backspace usage, mouse trajectory curvature and velocity, and active window switching frequency). The agent aggregates raw events locally and sends only statistical features in 5-minute batches. The backend computes an individual baseline and Z-scores, an ML service flags deviations consistent with cognitive fatigue or deep focus, and a task-reordering service suggests when to place demanding work. Medical diagnosis is out of scope.

The review answers three questions of the task: what approaches exist for detecting burnout and workload problems, what is already known, and which limitations the project has to take into account. It is organised into five themes: burnout theory and measurement; behavioural signals and machine learning; digital phenotyping; workload and productivity analytics; and privacy, ethics and legal aspects.

## 2. Search method

**How the search was done.** The search was run in October 2026 with a general web search engine, followed by opening the publisher, repository or preprint page of each candidate to check title, authors, year, venue, DOI and abstract. The queries were:

- keystroke dynamics stress detection workplace machine learning study;
- burnout detection machine learning systematic review wearable behavioral data;
- digital phenotyping mental health personal sensing review limitations;
- mouse dynamics cognitive fatigue detection keyboard mouse interaction;
- employee monitoring privacy trust algorithmic management workplace surveillance study;
- machine learning burnout prediction employees scoping review;
- title searches to confirm individual sources.

**Inclusion criteria.** Studies on stress, fatigue, drowsiness, cognitive load or burnout; studies using keyboard, mouse or other passive device data, or reviewing such approaches; work on privacy and trust in workplace monitoring; foundational works on the burnout concept. For the core of the review, publications from 2021–2026 were preferred, and older works are kept where they are foundational (Maslach, WHO) or the origin of an approach (keystroke and mouse dynamics).

**Exclusion criteria.** Sources that could not be opened, blog posts and vendor marketing pages, and papers on unrelated tasks (for example user authentication).

**What this review does not claim.** Scholar, IEEE Xplore, ACM Digital Library, Scopus and PubMed were not queried directly. Some pages (for example PMC, JMIR, MDPI and Crossref) could not be opened in the session, so the papers behind them are not used. Statements about a paper come from the page that was opened, which for most sources is the abstract page or the preprint text. The authors' limitations are reported only where the opened page states them. Items that need a full-text check are listed in Section 7.

**Result.** 18 sources are used (see `literature-table.md`): 13 peer-reviewed scientific publications, 3 scientific preprints (not peer-reviewed), and 2 standards or legal texts. Ten were published in 2021–2025 (for the two arXiv preprints the year is read from the identifier).

## 3. Thematic review

### 3.1. Burnout theory and measurement

The WHO ICD-11 describes burn-out (QD85) as "a syndrome conceptualized as resulting from chronic workplace stress that has not been successfully managed" with three dimensions: feelings of energy depletion or exhaustion, increased mental distance from one's job or negativism and cynicism related to it, and a sense of ineffectiveness and lack of accomplishment [1]. The classification applies the term only to the occupational context, and anxiety, mood, adjustment and stress-specific disorders are listed as exclusions. Maslach and Leiter review the burnout literature and its implications for psychiatry, covering assessment, engagement, conceptual models and outcomes, and point to three issues: the links between burnout and mental illness, attempts to redefine burnout as exhaustion alone, and the limited research on interventions [2].

Machine learning work on burnout itself is thin in the sources reviewed. Johnson and Shamroukh fit a random forest on a 57-question survey of employees of U.S. health systems (67 responses) and report that organisational culture factors such as job interference with home life predict burnout [16]. The data are cross-sectional survey answers, the sample is small and the authors call the work exploratory, so it shows that ML can be applied to burnout survey data but gives no evidence for detection from passive signals.

### 3.2. Behavioural signals and machine learning

**Keyboard dynamics.** Vizer et al. showed in an exploratory study that stress conditions can be told from non-stress conditions using keystroke and linguistic features of spontaneous writing, with accuracy comparable to affective computing methods, and noted that the approach needs no extra hardware and can adapt to the individual user [3]. Pepa et al. collected keyboard and mouse data from 62 volunteers in a web application with 8 tasks under different stress conditions and used Multiple Instance Learning with Random Forest. They separated three stress levels with 76% accuracy from keyboard data and 63% from mouse data [6].

**Mouse dynamics and cognitive load.** Grimes and Valacich induced low, medium and high cognitive load in a laboratory study and observed that under high load participants showed longer task durations, longer mouse movement distances, more direction changes and slower movement [5]. Cha and Min found a statistically significant difference of mouse movement frequency across three load levels (F(2,52) = 3.673, p = .032, 27 participants), while movement duration and pixel position change were not significant, so the signal is inconsistent [7].

**Fatigue and drowsiness.** Natnithikarat et al. predicted self-reported sleepiness (Karolinska Sleepiness Scale) of 18 participants during a one-hour office task from key down time, number of delete-key presses, mouse error and mouse velocity. The target was the difference from each participant's initial rating, and an SVM reached R = 0.70 (0.36 when raw scores were used) [8]. This is a preprint with a small, mostly male sample.

**Multimodal and field studies.** Naegelin et al. (2023) combined mouse, keyboard and heart rate variability (HRV) data from 90 participants in a simulated group office. Gradient boosting on mouse and keyboard features performed best (average F1 of 0.625 for perceived stress, 0.631 for arousal, 0.775 for valence), and SHAP plots were used to explain the models [10]. The follow-up field study (preprint, 2025) followed 36 office employees of one company for 8 weeks with 3,574 observations. A one-fits-all model had a Spearman correlation of only 0.078 under leave-one-subject-out validation, a personalised model averaged 0.188 on mouse and keyboard features (0.296 when the best model was chosen per participant), HRV models were generally worse, and the mean absolute error was not clearly better than predicting the mean [11]. The authors list a single company, a small sample, missing heart-rate data and limited keyboard feature granularity caused by local aggregation for privacy among the limitations. Unni et al. compared keystroke timing deviations of two participants (5-minute windows, each compared with the person's baseline) with HRV deviations and found little correlation; typing was bursty, so many windows contained too few bigrams [9].

**Interruptions.** Mark et al. ran a laboratory experiment with 48 participants answering emails. Interrupted conditions produced higher stress, frustration, time pressure and effort, while participants worked faster and made no more errors [4]. The study did not measure application or window switching itself, but it supports the idea that fragmented work is linked to stress.

### 3.3. Digital phenotyping

Spinazze et al. describe digital phenotyping as inferring individual behaviour from data generated by electronic devices, covering active data (such as surveys) and passive data collected during normal activity [12]; their paper is a scoping review protocol. Lee et al. reviewed 40 studies of passive smartphone data: most used several sensors, GPS was the most common source, 55% targeted mental health, supervised machine learning was used in 33 studies with accuracy between 65% and 98%, participant self-reports were the ground truth in most studies, 26 studies had fewer than 53 participants, machine learning studies often lacked appropriate validation, and only five studies addressed ethical or privacy issues [13]. Kargarandehkordi et al. reviewed 48 studies using wearable and smartphone sensors with AI for mental health and report limited ecological validity, heterogeneous data and small samples as recurring problems [14]. These reviews concern smartphones and wearables, not desktop input, but their conclusions on validation, sample size and ground truth apply to BOND.

### 3.4. Workload and productivity analytics

Al Akasheh et al. reviewed 52 studies of machine learning for employee turnover prediction; 50 of them used supervised learning, and salary and overtime are reported as the most critical predictors [15]. This is HR analytics based on organisational records rather than on interaction signals, and it concerns turnover, not burnout. No source reviewed here addresses scheduling or reordering tasks according to an individual's fatigue, which is the idea behind the BOND task service (see Section 7).

### 3.5. Privacy, ethics and legal aspects

GDPR Article 5(1) lists the principles that apply to processing of personal data: lawfulness, fairness and transparency; purpose limitation; data minimisation; accuracy; storage limitation; and integrity and confidentiality [18]. Data minimisation and purpose limitation correspond directly to the BOND design, in which raw input is processed on the device and only aggregated features leave it. Dorner and Fellner-Röhling ran an online experiment with 244 participants (mostly students) in which control of performance by a human raised performance while control by an algorithm did not, and being controlled reduced the likelihood of trusting the controlling party [17]. The experiment tested performance-threshold control, not monitoring or privacy, and the algorithm was a simple random rule, so it is only indirect evidence about how employees react to automated systems. Lee et al. found that only five of 40 digital phenotyping studies addressed ethics or privacy [13], and Naegelin et al. show a concrete privacy cost: local aggregation limited the keyboard features they could use [11]. The Law of the Republic of Kazakhstan on Personal Data and their Protection (No. 94-V) has been identified but its provisions have not yet been analysed (Section 7).

## 4. Critical discussion

1. **The targets differ from burnout.** The reviewed studies of keyboard and mouse signals target acute stress, arousal, sleepiness or cognitive load, usually in laboratory or simulated settings. None of the reviewed sources detects burnout, a chronic state, from passive input. This is a statement about the reviewed set only. BOND should therefore describe its output as indicators of deviation from a personal baseline, consistent with fatigue or stress, as the proposal does.
2. **Accuracy is moderate and field accuracy is low.** Laboratory results are in the range of 63–76% accuracy or F1 around 0.63 for perceived stress, while the only field study reviewed reports correlations below 0.1 for a general model and below 0.2 on average for personalised models [6, 10, 11]. The field preprint also notes that errors were not clearly better than predicting the mean.
3. **Personal baselines are supported.** Both the one-fits-all versus personalised comparison [11] and the use of per-person baselines or per-person normalisation [8, 9, 3] support BOND's choice of an individual baseline. The cost is that each user needs enough personal data before the model works.
4. **Ground truth comes from self-report.** Most studies, including the field study, rely on self-reports such as pop-up questionnaires [13, 11, 8]. This introduces bias and respondent burden, and it conflicts with a product that wants no manual check-ins during normal use, so self-reports are suited to the evaluation stage rather than to the product.
5. **Keyboard and mouse can replace wearables.** In the sources reviewed, mouse and keyboard features performed as well as or better than HRV [10, 11], which supports a desktop-only agent without extra hardware.
6. **Samples are small and sparse.** Sample sizes range from 2 to 90 participants in the studies reviewed here, and the digital phenotyping reviews report the same problem [13, 14]. Typing in real work is bursty, so short windows can have too little data [9].
7. **Privacy is under-studied.** Few studies address ethics and privacy [13], and there is a measurable trade-off between local aggregation and feature detail [11].

## 5. Limitations the project takes into account

- **Dataset size.** No labelled burnout or fatigue dataset is available to the team; published datasets are small and often not shared. BOND plans synthetic data and volunteer data for evaluation.
- **Self-report bias.** Reference labels from volunteers will be subjective and cost the volunteers effort; their number and frequency must be kept low.
- **Generalisation.** Results from students and from simulated offices may not transfer to IT teams, and a model trained on one person's data may not transfer to another; this supports per-person baselines.
- **Privacy.** Aggregating raw events on the device limits the features available; the effect on detection quality has to be measured.
- **False alarms and errors.** In the field study the prediction error was not clearly better than a mean predictor. BOND therefore needs a rule-based baseline for comparison and cautious wording of alerts. This is a design consequence drawn from the cited result, not a number reported for false alarms by the sources.
- **Scope of claims.** The system must not claim a diagnosis of burnout.

## 6. Implications for BOND

1. Keep the Z-score and personal baseline as the starting point and treat ML models as an addition (supported by [11]; consistent with the proposal).
2. Use keyboard features (dwell and flight time, delete-key rate) and mouse features (velocity, direction changes) as the core signals [3, 6, 10, 8, 5]; treat mouse curvature and window switching as weaker, because the evidence for them in the reviewed set is mixed or indirect [7, 4].
3. Plan the evaluation with volunteers, a small number of optional self-reports as reference, and a rule-based baseline; state realistic targets in the requirements and the verification plan.
4. Name the output a fatigue or stress indicator, not a burnout detector.
5. Make privacy requirements explicit, referring to data minimisation and purpose limitation [18], and measure the cost of local aggregation.
6. Choose window length with the sparse-typing problem in mind [9]; the 5-minute batches in the proposal need to be tested.
7. Gradient boosting is a reasonable candidate model for mouse and keyboard features with labels [10]; because LightGBM is supervised, the team must decide what it is trained on (synthetic labels or volunteer self-reports).

## 7. Open items to check before submission

- Read the full texts of the key papers (Pepa et al., both Naegelin et al. papers, Maslach and Leiter) and complete the limitations column of the table; for several rows it contains only what the abstract page states.
- Epp, Lippold and Mandryk, "Identifying emotional states using keystroke dynamics", CHI 2011, pp. 715–724 (cited in the proposal) was seen only as a reference inside another paper (Unni et al.). Open the original and add it.
- Volume, issue and pages of Maslach and Leiter (2016) were not shown on the pages opened; confirm them at the DOI. Likewise, the claim in the proposal that burnout is associated with lower productivity and higher turnover must be checked in the full text of this paper or replaced by a source that was read.
- Analyse the Law of the Republic of Kazakhstan No. 94-V on Personal Data and their Protection (adilet.zan.kz) and cite the relevant articles on consent, purpose and storage.
- Search for sources on task scheduling according to fatigue or focus and on the Maslach Burnout Inventory (original instrument); neither was found yet.
- Run the same queries in Google Scholar, IEEE Xplore, ACM Digital Library, Scopus and PubMed and add relevant peer-reviewed papers.

## References

[1] World Health Organization. *International Classification of Diseases, 11th Revision (ICD-11)*, QD85 Burn-out. https://icd.who.int/. Standard; definition text checked on a mirror of the ICD-11 entry.

[2] C. Maslach and M. P. Leiter. Understanding the burnout experience: recent research and its implications for psychiatry. *World Psychiatry*, 2016. DOI: 10.1002/wps.20311.

[3] L. M. Vizer, L. Zhou and A. Sears. Automated stress detection using keystroke and linguistic features: An exploratory study. *International Journal of Human-Computer Studies*, 67(10):870–886, 2009. DOI: 10.1016/j.ijhcs.2009.07.005.

[4] G. Mark, D. Gudith and U. Klocke. The cost of interrupted work: more speed and stress. In *Proc. CHI 2008*, pp. 107–110, 2008.

[5] M. Grimes and J. Valacich. Mind over mouse: The effect of cognitive load on mouse movement behavior. In *Proc. ICIS 2015*, 2015. https://aisel.aisnet.org/icis2015/proceedings/HCI/9.

[6] L. Pepa, A. Sabatelli, L. Ciabattoni, A. Monteriù, F. Lamberti and L. Morra. Stress detection in computer users from keyboard and mouse dynamics. *IEEE Transactions on Consumer Electronics*, 67(1):12–19, 2021. DOI: 10.1109/TCE.2020.3045228.

[7] G.-E. Cha and B.-C. Min. Correlation between unconscious mouse actions and human cognitive workload. In *CHI Conference on Human Factors in Computing Systems Extended Abstracts (CHI '22)*, 2022. arXiv:2204.08559.

[8] S. Natnithikarat, S. Lamyai, P. Leelaarporn, N. Kunaseth, P. Autthasan, T. Wisutthisen and T. Wilaiprasitporn. Drowsiness detection for office-based workload with mouse and keyboard data. Preprint, arXiv:1909.04580.

[9] S. Unni, S. S. Gowda and A. F. Smeaton. An investigation into keystroke dynamics and heart rate variability as indicators of stress. Preprint, arXiv:2111.09243.

[10] M. Naegelin, R. P. Weibel, J. I. Kerr, V. R. Schinazi, R. La Marca, F. von Wangenheim, C. Hoelscher and A. Ferrario. An interpretable machine learning approach to multimodal stress detection in a simulated office environment. *Journal of Biomedical Informatics*, 139:104299, 2023. DOI: 10.1016/j.jbi.2023.104299.

[11] M. Naegelin, R. P. Weibel, J. I. Kerr, F. von Wangenheim, V. R. Schinazi, R. La Marca, C. Hoelscher, U. M. Nater and A. Ferrario. One does not fit all: Detecting work-related stress from mouse, keyboard, and cardiac data in the field. Preprint, medRxiv, 2025, not peer reviewed. DOI: 10.1101/2025.08.02.25332538.

[12] P. Spinazze, Y. Rykov, A. Bottle and J. Car. Digital phenotyping for assessment and prediction of mental health outcomes: a scoping review protocol. *BMJ Open*, 9(12):e032255, 2019. DOI: 10.1136/bmjopen-2019-032255.

[13] K. Lee, T. C. Lee, M. Yefimova, S. Kumar, F. Puga, A. Azuero, A. Kamal, M. A. Bakitas, A. A. Wright, G. Demiris, C. S. Ritchie, C. E. Z. Pickering and J. N. Dionne-Odom. Using digital phenotyping to understand health-related outcomes: A scoping review. *International Journal of Medical Informatics*, 174:105061, 2023. DOI: 10.1016/j.ijmedinf.2023.105061.

[14] A. Kargarandehkordi, S. Li, K. Lin, K. T. Phillips, R. M. Benzo and P. Washington. Fusing wearable biosensors with artificial intelligence for mental health monitoring: A systematic review. *Biosensors*, 15(4):202, 2025. DOI: 10.3390/bios15040202.

[15] M. Al Akasheh, E. F. Malik, O. Hujran and N. Zaki. A decade of research on machine learning techniques for predicting employee turnover: A systematic literature review. *Expert Systems with Applications*, 238:121794, 2024. DOI: 10.1016/j.eswa.2023.121794.

[16] T. Johnson and S. Shamroukh. Assessing the predictive influence of organizational culture on employee burnout within health systems: Insights and strategic implications. *Artificial Intelligence in Health*, 2(3):77–94, 2025. DOI: 10.36922/aih.5127.

[17] V. Dorner and G. Fellner-Röhling. Performance consequences of automated workplace control. *Frontiers in Behavioral Economics*, 4, 2025. DOI: 10.3389/frbhe.2025.1647057.

[18] Regulation (EU) 2016/679 of the European Parliament and of the Council of 27 April 2016 (General Data Protection Regulation), Article 5.
