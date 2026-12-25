# Privacy rules and data flow

This file is the single source for privacy rules. If another document says something else, this one is right.

## Rules

| Data | Where it is | Who can see it | How long |
|---|---|---|---|
| Raw key and mouse events | Memory of the employee's computer | Nobody | Until the 5-minute window closes |
| Typed text, key codes, window titles, URLs, screenshots | Never collected | – | – |
| Process name of the active app | Memory; replaced by a category at once | Nobody | Milliseconds |
| 5-minute summaries | Local store and server, under a pseudonymous ID | The employee | 90 days |
| Baseline, Z-scores, daily level | Server (MVP), under a pseudonymous ID | The employee | 90 days |
| Name, e-mail, link to the pseudonymous ID | `gateway.users` only | The employee; an administrator sees the account, not the metrics | Until the account is deleted |
| Team totals | Server | Team lead, HR; only for 5 or more active people | 90 days |
| Support request | Server | HR, with the name; only if the employee sent it (FR-41) | Until withdrawn or closed |

Summaries under a pseudonymous ID are **personal data**, because the gateway can link the ID to a person. Only team totals are anonymous.

**Outside working hours** the agent records only active minutes (FR-44).
**Local-only mode** (FR-16, Should): everything is computed on the device; one daily level per person goes to the server for the team totals.

## Pilot

No server is used. The agent keeps its summaries in a local file, the scoring code runs on the same computer, and the daily question is answered there. Each volunteer sends us only totals: number of scored days, alerts, matches with their answers and the mean shift of each signal. The file is deleted by the volunteer. Real data of volunteers is never copied to our laptops or to the repository.

## Kazakhstan law

This is our own reading; we are not lawyers. *To be confirmed by the supervisor.*

| Rule | What it means for BOND | Requirement |
|---|---|---|
| Law No. 94-V: consent and its withdrawal | Nothing is collected before consent; withdrawal stops collection | FR-31, FR-34, NFR-25a |
| Law No. 94-V, Art. 12: storage in Kazakhstan. In force since 1 January 2016; the wording was extended to digital objects on 25 August 2026 | Every database and backup is in Kazakhstan | NFR-26 |
| Order No. 179/НҚ, clause 14: storage in a server room or data centre in Kazakhstan | A laptop probably does not meet this. Until it is clarified, our laptops hold generated data and our own test data only | NFR-26 |
| Law No. 94-V, Art. 19-1 (since 18 January 2026): limits on decisions made only by automated processing | BOND makes no decision about a person; the screen says that an algorithm computes the level | NFR-27 |
| Law No. 230-VIII on AI (since 18 January 2026): no determination of emotions without consent; users are told that AI is used | BOND does not estimate emotions and collects nothing before consent | FR-31, NFR-27 |

Sources: [UpperSetup commentary on Law No. 94-V](https://uppersetup.com/en/blog/personal-data-and-localisation-in-kazakhstan-in-2026-law-no), [EY on the AI law](https://www.ey.com/en_kz/technical/tax-alerts/2025/12/law-on-artificial-intelligence-kazakhstan), both accessed 25 December 2026. We have not checked the articles against the official text on adilet.zan.kz yet.

**Question for the supervisor:** may the server with data of real people run on a laptop, or is hosting in a data centre in Kazakhstan required?

## Contradictions found in the October documents

| # | Contradiction | Rule now | Corrected in |
|---|---|---|---|
| 1 | `interview_full.md` (D1) computes the baseline on the device, `architecture.md` on the server | Server in the MVP, own computer in the pilot | ADR-002 |
| 2 | FR-16 and PR-4 let local-only mode send "only anonymous team statistics", which one computer cannot produce | One daily level under the pseudonymous ID | FR-16, PR-4 |
| 3 | Summaries on the server were treated as anonymous | They are pseudonymous and therefore personal data | This file |
| 4 | FR-23 forbids any view of one person, but HR sees a name in a support request | The only exception, started by the employee | FR-41, Roles |
| 5 | FR-08 measures work after hours, while the prototype says "It never observes personal time" | Active minutes only | FR-44, screen text |
| 6 | `existing-systems-comparison.md` says BOND does not read application identity, but FR-06 maps the process name to a category | The name is read in memory and never stored or sent | Systems comparison |
