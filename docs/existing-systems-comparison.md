# Existing Systems for Computer-Activity Monitoring and Workload Analytics: A Comparison with BOND, a Privacy-First Burnout Prevention Service

Baktiyar Kuanysh, Yernur Syrlibayev
Astana IT University, Astana, Kazakhstan
Supervisor: Nursultan Khaimuldin Gazizovich

## Abstract

BOND is a service that looks for early signs of cognitive fatigue in how a person types and moves the mouse, scores them against that person's own baseline, and uses the result to plan workload. This paper checks what existing tools already do in this area. We compare five systems (RescueTime, ActivityWatch, Microsoft Viva Insights, Time Doctor and ActivTrak) on nine criteria covering the data they collect, burnout and workload-risk detection, personal baselines, privacy, employee control, manager views, integrations, deployment and price. All claims come from vendor documentation retrieved on 12 October 2026. In the pages we reviewed, none of the systems estimates fatigue from interaction dynamics, scores deviation from an individual statistical baseline, or links the estimate to task planning, which is the gap BOND targets.

**Index Terms** — burnout, cognitive fatigue, digital phenotyping, keystroke dynamics, employee monitoring, privacy by design, workload planning

## I. Introduction

This paper puts BOND next to the tools that already watch how people work on a computer, whether to measure time, productivity, workload or wellbeing. We wanted answers to two plain questions: what do these tools actually do about fatigue and burnout, and how do they treat the privacy of the people they observe?

### A. Why These Five Systems

RescueTime, Microsoft Viva Insights, Time Doctor and ActivTrak are the established products our project proposal names as the closest alternatives. Together they cover personal time analytics, organization-level wellbeing analytics and screenshot-capable employee monitoring. Two of them, ActivTrak and Viva Insights, openly advertise burnout or workload-risk views. We added ActivityWatch as the open-source, local-first reference point, because it shows what a purely local design can and cannot do with the same kind of data.

### B. Considered but Left Out

Hubstaff appears in the problem statement of the proposal. We kept it out to stay within five systems, since it sits in the same screenshot-and-activity-tracking category as Time Doctor. After supervisor feedback we should either update Objective 3 of the proposal to match this list or swap Hubstaff in for one of the five. We also did not assess wellbeing-survey platforms such as Microsoft Viva Glint, because those rely on questionnaires rather than passive telemetry.

## II. Method and Criteria

### A. Evidence Rules

- Every factual statement carries a numbered citation. Each reference was opened, or returned by search, on 15 October 2026.
- We preferred the vendors' own material: pricing pages, help centers, privacy policies and Microsoft Learn. Sources marked *third-party* are reviews or reseller pages and count as weaker evidence.
- **Unknown** means we could not verify a feature or value in the sources we read; it does not mean the feature is missing. **Not documented** means the vendor pages we read simply do not mention it.
- Features and prices change quickly, so all values need a re-check before the final defense.

### B. Criteria

Table I lists the nine criteria and explains why each matters for BOND.

**Table I — Comparison Criteria**

| # | Criterion | Why it matters for BOND |
|---|-----------|--------------------------|
| C1 | Data collected | BOND gathers only aggregated interaction dynamics and never looks at content. |
| C2 | Burnout, fatigue and workload-risk detection | The core job of BOND. |
| C3 | Personalisation (individual baseline) | BOND scores how far a person drifts from their own norm. |
| C4 | Privacy model: what is stored and where | Privacy by design is a project pillar. |
| C5 | Transparency and control for the employee | See your own data, pause it, delete it. |
| C6 | Manager and organization view | BOND allows only aggregated, anonymized manager views. |
| C7 | Integration options | Needed for task planning now and production use later. |
| C8 | Deployment model and licence | Cloud or local, closed or open source. |
| C9 | Price | Must be affordable for target IT teams. |

## III. Comparison

The results are in Tables II–IV. **Yes**: confirmed in vendor documentation. **Partial**: limited or conditional. **No**: the vendor documentation says it is not done. **Not documented** and **Unknown** are defined in Section II-A.

## IV. System Descriptions

### A. RescueTime

RescueTime tracks automatically which application or website is in focus and for how long, then sorts the time into categories. Premium adds focus sessions that block distracting sites, goals and alerts, and offline-time tracking, while the Teams plan brings shared reports and admin controls [1]. Its privacy policy says it never collects keystrokes, form input, screenshots or page content, and that default team setups show individual data only in aggregated form [2]. In short, it tells you where the time went; nothing we read describes any attempt to estimate fatigue or burnout.

### B. ActivityWatch

ActivityWatch is a free, open-source time tracker that runs on the user's own machine and watches applications and websites. Everything is stored in a local SQLite database and nothing is sent to a server [5]. It can be extended with "watchers" and exposes a local API [5], [6]. Of the five systems it is the best example of a local-first privacy model, but it is built for one person: no manager view, and no documented fatigue or workload-risk analysis.

### C. Microsoft Viva Insights

Viva Insights lives inside the Microsoft 365 ecosystem. Personal insights summarize the user's own email, meeting, call and chat metadata, and only that user can see them; they suggest focus time, breaks and quiet hours [8], [9]. Manager and leader insights highlight work patterns linked to burnout, such as after-hours work and meeting overload, using de-identification, aggregation and differential privacy, and organization insights apply a minimum group size of five [10]–[12]. It is the closest existing system to BOND's role model, with a private employee view and an aggregated manager view. The difference is the signal: Viva uses collaboration metadata rather than interaction dynamics, and it only works inside the Microsoft 365 stack.

### D. Time Doctor

Time Doctor is an employee time-tracking and monitoring platform. Its pricing page lists automatic time tracking, optional screenshots, web and app usage reports, productivity ratings, work-life balance analytics and, on Premium, unusual-activity reports with mouse-jiggler and irregular-keyboard-activity detection [16]. Screen video recording is a paid add-on [17]. Employees can see the same data as their managers, and whether a screenshot can be deleted depends on a company setting [18]; admins may blur screenshots [19]. Its keyboard and mouse analysis is listed under unusual-activity detection, not under individual fatigue estimation [16].

### E. ActivTrak

ActivTrak is a workforce-analytics platform that classifies application and website activity. Its Workload Balance report places users into under-utilized, healthy or over-utilized groups to flag burnout risk and disengagement [22], based on how productive time compares with goals [28]. It does not log keystrokes; screenshots are off by default and sold as a separate add-on [23], [24]. Burnout risk here comes from how many productive hours someone logs, not from how they use the keyboard and mouse.

## V. Gap Analysis and Conclusion

### A. What the Existing Tools Cover

Existing tools cover time and productivity analytics (RescueTime, ActivityWatch, Time Doctor), workload views built on hours and utilization (ActivTrak, Time Doctor), and aggregated wellbeing views built on collaboration metadata (Viva Insights).

### B. What the Reviewed Documentation Does Not Show

In the pages we read, none of the five systems:

1. estimates cognitive fatigue from interaction dynamics such as keystroke dwell and flight time, backspace rate, mouse trajectory or window-switching frequency (Time Doctor's keyboard and mouse analysis is described only as unusual-activity detection [16]);
2. scores deviation from an individual statistical baseline (see C3 in Table II: either not documented, or thresholds set by the organization);
3. offers both a private employee view and a manager view limited to aggregated data while processing raw input events on the device, so that only aggregate features leave it. ActivityWatch keeps data local but has no manager view; Viva Insights has the aggregated manager view but uses a different data source; the monitoring tools send per-employee data to a cloud service [18], [22];
4. feeds a fatigue estimate into task planning, for example by placing demanding work in high-focus periods. We found no system that documents this.

### C. Why This Matters

Research on keystroke dynamics reports that typing patterns carry information about emotional state and stress [30], [31]. As far as we could verify, the commercial tools above do not build on that research. BOND therefore aims at a specific combination: early fatigue indication that is employee-centred, privacy-preserving, measured against a personal baseline and tied to workload planning, instead of time tracking or management-side monitoring.

**Table II — Comparison of Existing Systems: Data, Burnout Detection and Personalisation (C1–C3)**

| | RescueTime | ActivityWatch | MS Viva Insights | Time Doctor | ActivTrak |
|---|---|---|---|---|---|
| **C1 Data collected** | App name, website URL, window title, start and end times, device and user name [2]. Never keystrokes, form input, screenshots or page body content [2]. | Active application and window title by default; more through optional "watchers" [6]. | Metadata of email, meetings, Teams calls and chats, such as start and end times and subject lines [9]. No computer-input data. | Time, apps and websites, screenshots at set intervals, and optional video recording as a paid add-on [16], [17]. | App and website activity, active and passive time [23]. No keystroke logging; screenshots only with a paid add-on, triggered by alarms [23], [24]. |
| **C2 Burnout, fatigue, workload risk** | Not documented. Premium offers goals, alerts and focus sessions [1]. | Not documented. The project describes use cases such as measuring work-life balance, as mirrored on a third-party forum [7]; this is a possible use, not a built-in feature. | Partial. Manager and leader insights point to patterns that can lead to burnout: after-hours work, meeting overload, too little focus time [12]. | Partial. The Standard plan lists "Work-life Balance Analytics" [16]. The pages we reviewed do not explain how it works. | Partial. Workload Balance sorts users into under-, healthy or over-utilized by comparing productive time with goals and thresholds [22], [28]. |
| **C3 Own baseline** | Not documented. Users define their own goals and categories [1]. | Not documented. | Unknown. Personal insights are generated per user [8], but the pages we read do not say whether a statistical personal baseline is used. | Not documented. Productivity ratings are configured by the admin [16]. | Partial. Goals and thresholds come from the organization [22]. "Coaching Opportunities" separates long-term patterns from anomalies [26], but the method is not documented. |

**Table III — Comparison of Existing Systems: Privacy, Employee Control and Manager View (C4–C6)**

| | RescueTime | ActivityWatch | MS Viva Insights | Time Doctor | ActivTrak |
|---|---|---|---|---|---|
| **C4 Privacy model** | Cloud. Data lives on RescueTime servers, encrypted in transit and at rest; URLs are trimmed before storage [2]. | Local only. Data stays in a local SQLite database and is never sent to a server [5]. | Cloud (Microsoft 365). Personal insights are computed from the user's own data; manager and leader views use de-identification, aggregation and differential privacy [8], [9], [12]. | Cloud. Screenshots are optional, admins can blur them (irreversibly), and they are kept on servers for 6 months before moving to cold storage [19], [20]. | Cloud. Screenshots and screen views are off by default; data hashing and anonymized or aggregated data options exist [23]–[25]. |
| **C5 Employee transparency and control** | Yes. Users can erase logged time, delete the account, and limit logged details and tracked sites [2], [3]. In team accounts, personal and distracting activity stays hidden from admins [4]. | Yes. The user can export, delete or back up all data [5]. | Yes. Personal insights are visible only to the user, and an end-user opt-out control exists [8], [10]. | Partial. Users see the same data as their managers, including all screenshots. Deleting screenshots works only if the company enables it [18]. | Partial. Role-based access lets employees see their data without seeing other people's [24]. Employee-side pause or deletion is not documented in the pages we read. |
| **C6 Manager and organization view** | Team plan: shared goals and reports, admin controls [1]. The default team setup does not share individual data in non-aggregated form [2]. | None. It is a single-user tool [5]. | Yes. Aggregated, de-identified views with a minimum group size (default 5, never lower than 5) for organization insights [10], [11]. | Yes. Managers see per-employee reports, screenshots included [18]. | Yes. Managers see team and individual views in Workload Balance [22]; individual-level access can be limited to certain roles [24]. |

**Table IV — Comparison of Existing Systems: Integrations, Deployment and Price (C7–C9)**

| | RescueTime | ActivityWatch | MS Viva Insights | Time Doctor | ActivTrak |
|---|---|---|---|---|---|
| **C7 Integrations** | Calendar integration (Premium) [1]. Anything beyond that: unknown. | Local REST API and modular watchers [5], [6]. | Native to Microsoft 365, Teams and Outlook [8]; HR data upload and Power BI templates for analysts [10]. | "60+ integrations" on the Standard plan [16]. | ActivConnect API and HRIS integration (add-ons) [27]. |
| **C8 Deployment and licence** | Cloud SaaS with a desktop client; closed source [2]. | Local desktop app; open source under MPL-2.0 [5]. | Cloud service inside Microsoft 365; needs an Exchange Online licence and Teams [8]. Closed source. | Cloud SaaS with a desktop client; closed source [16]. | Cloud SaaS with a Windows and macOS agent; closed source [23]. |
| **C9 Price** | Lite free. Premium: $12/month or $78/year. Teams: $9/user/month or $72/user/year, 2-seat minimum [1]. | Free [5]. | Personal insights come with the Microsoft 365 app [8]; premium and manager insights need an extra licence. Price unknown: third-party sources disagree (about $4–6 per user per month for Viva Insights, $9–12 for the Viva suite) [13]–[15]. | Basic $6.67, Standard $11.67, Premium $16.70 per user/month billed annually; $8, $14, $20 billed monthly; Enterprise on request; paid add-ons [17]. | Free (3 users, 30 days of data); Essentials $10/user/month billed annually [21]. Professional about $19/user/month, third-party only [29]. |

### D. Qualifications

- BOND does not claim to be more accurate than these tools. Its detection quality will be measured in the evaluation phase against a rule-based baseline.
- Not finding something in vendor documentation does not prove it is missing from the product. Items marked Unknown or Not documented should be checked through vendor demos or trial accounts where possible.
- ActivTrak and RescueTime both state that they do not log keystrokes [2], [24], so project documents must not call them keyloggers. The honest contrast is that they log application and website usage (and, for ActivTrak, can optionally capture screenshots), whereas BOND never reads content, and the name of the active application is replaced by a category on the device and never stored or sent.

## References

[1] RescueTime, "RescueTime plans," Help Center. Available: https://help.rescuetime.com/article/387-rescuetime-plans. Accessed: Oct. 12, 2026.

[2] RescueTime, "Privacy policy," version dated Jul. 10, 2023. Available: https://rescuetime.com/privacy. Accessed: Oct. 12, 2026.

[3] RescueTime, "Monitoring options," Help Center. Available: https://help.rescuetime.com/article/45-monitoring-options. Accessed: Oct. 12, 2026.

[4] RescueTime, "Getting started with timesheets for teams: What your team can see," Help Center. Available: https://help.rescuetime.com/article/451-for-members-getting-started-with-timesheets-for-teams. Accessed: Oct. 12, 2026.

[5] ActivityWatch, "Frequently asked questions," ActivityWatch Documentation. Available: https://docs.activitywatch.net/en/latest/faq.html. Accessed: Oct. 12, 2026.

[6] ActivityWatch, "ActivityWatch: Open-source time tracker," project website. Available: https://activitywatch.net/. Accessed: Oct. 12, 2026.

[7] (Third-party) Cloudron Forum, "ActivityWatch app listing discussion." Available: https://forum.cloudron.io/post/10909. Accessed: Oct. 12, 2026.

[8] Microsoft, "Viva Insights app in Teams and on the web," Microsoft Support. Available: https://support.microsoft.com/en-gb/viva/insights/viva-insights-app-in-teams-and-on-the-web. Accessed: Oct. 12, 2026.

[9] Microsoft, "Personal insights FAQ," Microsoft Learn. Available: https://learn.microsoft.com/en-us/viva/insights/personal/overview/mya-faq. Accessed: Oct. 12, 2026.

[10] Microsoft, "Customize Viva Insights privacy settings," Microsoft Learn. Available: https://learn.microsoft.com/en-us/viva/insights/advanced/setup-maint/privacy-settings. Accessed: Oct. 12, 2026.

[11] Microsoft, "Privacy considerations for Viva Insights," Microsoft Learn. Available: https://learn.microsoft.com/en-us/viva/insights/privacy/privacy-considerations. Accessed: Oct. 12, 2026.

[12] Microsoft, "Microsoft Viva Insights overview: manager and leader insights, de-identification, differential privacy." Available: https://workplaceinsights.microsoft.com/?p=1953. Accessed: Oct. 12, 2026.

[13] (Third-party) BYU-Idaho IT, "Microsoft Viva tools licence summary." Available: https://td.byui.edu/TDClient/79/ITHelpCenter/KB/PrintArticle?ID=15507. Accessed: Oct. 12, 2026.

[14] (Third-party) Klucze Soft, "Microsoft Viva Suite vs. individual apps." Available: https://kluczesoft.pl/pomoc/wiedza/porownania/microsoft-viva-suite-vs-individual-apps. Accessed: Oct. 12, 2026.

[15] (Third-party) EPC Group, "Viva Suite guide." Available: https://www.epcgroup.net/microsoft-viva-topics. Accessed: Oct. 12, 2026.

[16] Time Doctor, "Pricing and plan features." Available: https://timedoctor.com/pricing. Accessed: Oct. 12, 2026.

[17] Time Doctor, "Time Doctor pricing plans and features," Support. Available: https://support.timedoctor.com/knowledge/time-doctor-pricing-plans-and-features. Accessed: Oct. 12, 2026.

[18] Time Doctor, "Employee privacy and safety concerns for Time Doctor users," Help. Available: https://help.timedoctor.com/employee-privacy-and-safety-concerns-for-time-doctor-users. Accessed: Oct. 12, 2026.

[19] Time Doctor, "How to blur screenshots," Support. Available: https://support.timedoctor.com/migration/knowledge/how-to-set-up-blurred-screencasts. Accessed: Oct. 12, 2026.

[20] Time Doctor, "Screenshot storage and access for security and privacy," Help. Available: https://help.timedoctor.com/article/118-screenshot-storage-and-access-for-security-and-privacy. Accessed: Oct. 12, 2026.

[21] ActivTrak, "Pricing." Available: https://www.activtrak.com/pricing/. Accessed: Oct. 12, 2026.

[22] ActivTrak, "Workload balance," Support. Available: https://support.activtrak.com/hc/en-us/articles/17686125435035. Accessed: Oct. 12, 2026.

[23] ActivTrak, "What data ActivTrak collects," Support. Available: https://support.activtrak.com/hc/en-us/articles/360050977352. Accessed: Oct. 12, 2026.

[24] ActivTrak, "Data privacy controls," Support. Available: https://support.activtrak.com/hc/en-us/articles/360053092432. Accessed: Oct. 12, 2026.

[25] ActivTrak, "Data privacy and the ActivTrak platform," Support. Available: https://support.activtrak.com/hc/en-us/articles/4414165344795. Accessed: Oct. 12, 2026.

[26] ActivTrak, "Preventing employee burnout," Support. Available: https://support.activtrak.com/hc/en-us/articles/360057628671. Accessed: Oct. 12, 2026.

[27] ActivTrak, "Plans and add-ons," Support. Available: https://support.activtrak.com/hc/en-us/articles/360027324491. Accessed: Oct. 12, 2026.

[28] ActivTrak, "5 essential reports for managers: What to review daily, weekly and monthly," ActivTrak Blog. Available: https://www.activtrak.com/blog/5-essential-reports-for-managers-what-to-review-daily-weekly-and-monthly. Accessed: Oct. 12, 2026.

[29] (Third-party) Capterra UK, "ActivTrak pricing details." Available: https://www.capterra.co.uk/software/135366/activtrak. Accessed: Oct. 12, 2026.

[30] C. Epp, M. Lippold, and R. L. Mandryk, "Identifying emotional states using keystroke dynamics," in Proc. ACM Conf. Human Factors Comput. Syst. (CHI), 2011, pp. 715–724, doi: 10.1145/1978942.1979046.

[31] L. M. Vizer, L. Zhou, and A. Sears, "Automated stress detection using keystroke and linguistic features: An exploratory study," Int. J. Hum.-Comput. Stud., vol. 67, no. 10, pp. 870–886, 2009, doi: 10.1016/j.ijhcs.2009.07.005.
