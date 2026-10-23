BOND: User Interviews (BURN-8) 

Baktiyar Kuanysh 

Yernur Syrlibayev 

Astana IT University, diploma project. Supervisor: Nursultan Khaimuldin Gazizovich October 2026 

**1 Interview Guide** 

**1.1 Goal** 

We want to check if the problem behind BOND is real and what people need to trust it. We ask: • How do people notice that they are tired from work? 

• What tools do they use now? 

• What do they think about tools that track computer activity? 

• What privacy rules and type of advice would they accept? 

We do not collect any computer data in the interviews. 

**Who we interview:** developers and other office workers (main users), team leads and HR (users of the team view), and teachers (a second group). Target: 3–5 interviews of 20–30 minutes. 

**1.2 Consent text** 

We are students at Astana IT University. Our diploma project, BOND, helps people notice work tiredness early. This talk takes 20–30 minutes. Taking part is voluntary: you can skip any question or stop at any time. We will not use your name or your company’s name; you will be shown only as P1, P2, and so on. Short quotes may appear in our report. You can ask us to delete your answers before the report is finished. Do you agree? 

**1.3 Questions** 

1\. What is your role, and how do you work (office, remote, hybrid)? 

2\. Think about the last time you were very tired from work. How did you notice it? 3\. How do you know it is time for a break? Have you told anyone at work that you were tired? 4\. Do you see tiredness in other people (colleagues, team, students)? What are the signs? 5\. How do you track your own state now (apps, diary, nothing)? 

6\. Have you used time trackers or activity trackers? How did you feel about them? 

*Then we read a short description of BOND: it runs in the background, takes no screenshots, does not read text, and only measures work rhythm (typing, mistakes, mouse, window switching). It compares* 

1  
*you with your own normal level. Only you see your data. A manager sees only an anonymous team overview.* 

7\. What is your first reaction? What is useful, and what is worrying? 

8\. Would you install it? When yes, when no? Who must never see the data? 9\. How would you like to get advice? When would it be annoying? 

10\. What would make you stop using it? 

**Closing:** What did we not ask? May we contact you to test a prototype? 

**2 Interview Notes** 

**Code Role Work Experience** 

P1 University instructor On campus 2 months (+ tutoring) P2 Backend developer, startup Remote 1 year 

P3 Backend developer, finance sector   
Hybrid 3 years 

P4 Physics and maths teacher Not stated 4 years All answers were given in writing. Names and companies are removed.   
**P1, university instructor.** Very tired during the first midterm week: a lot of grading and many student requests. 

• “I am looking at the same paragraph but not really understanding it anymore.” • “I might not be typing much, but that does not mean I am not working.” 

• Switches often between documents and between keyboard languages, and wants the tool to learn this. 

• “In a small group, it might still be possible to guess whose results are being shown.” • Wants a quiet notification that can be postponed, and a “teaching mode”. **P2, backend developer.** Tired after a week of parallel tasks and a production incident. • “I kept re-reading the same code and making small mistakes.” 

• The company uses Hubstaff with screenshots: “It feels more like control than help.” • “Much of my work is reading code, not typing.” 

• Would install it only if data stays local and it is not mandatory. 

**P3, backend developer.** Tiredness grows after several days of parallel tasks. • “I keep re-reading the same thing \[. . . \] and start making small typos.” 

• The team is open, and the lead often asks about workload. (This is a counter-example.) • Says no if “the data goes to the company server”. 

• *Note: answers to Q10 and Q12–Q19 are almost the same, word for word, as P2’s. We count them as one source.* 

2  
**P4, physics and maths teacher.** Works 7 days a week, about 35–40 hours. • “I only notice a problem after it has already grown.” 

• Has never told anyone at work about being tired. 

• Order of importance: local processing, then pause and delete, then no access for the boss. Open source matters least. 

• Would stop if the tool “sent any data off my device”. 

• *Note: some answers contradict each other, and the closing question was not asked. We use P4 only for privacy and notification topics. Most of P4’s work is face to face, so BOND would not see it.* 

**3 Findings** 

**3.1 Limitations** 

• Only 4 interviews. 

• P2 and P3 count as one source for the overlapping answers. 

• The interviews show what people say, not what the data shows. 

**Rule:** a finding is *Verified* if 2 or more independent interviews support it. Otherwise it is an *Assump tion*. 

3  
**3.2 Verified facts** 

**ID Finding Sources Leads to** 

V1 People notice tiredness late, by feeling. Nobody tracks work 

tiredness. 

V2 First signs: re-reading, small mistakes, slow simple tasks. 

V3 Energy peaks at different times for different people. 

V4 Much work has little typing (reading, calls, teaching). 

V5 Screenshots and being judged feel like control. 

V6 Data must stay on the device. Sending it to a server is a reason to refuse. 

V7 Managers, HR and outside companies must not see personal 

data. 

V8 Pause and full delete, without asking anyone. 

V9 Use must be voluntary, not forced by the employer. 

V10 Advice must be quiet and must not interrupt calls, classes or focus. 

V11 People stop if advice is wrong, the PC gets slow, or data use is unclear. 

**3.3 Assumptions to test**   
P1–P4 Show a trend against the person’s own baseline (R1) 

P1, P2, P3 Keep error-rate and typing-speed features 

P1–P4 Personal baseline; no fixed “hard tasks in the morning” rule 

P1, P2, P4 Low input \= “no data”, not tiredness (R2) 

P1, P2, P4 Keep: no screenshots, no content P2/P3, P4, P1 Decision D1 

P1, P2/P3, P4 No personal view for any other role (R3) 

P1, P4 R4 

P1, P2/P3, P4 Opt-in consent (R5) 

P1, P2/P3, P4 Daily summary, snooze, “do not disturb” mode (R6) 

P1, P2/P3, P4 Few false alarms; low CPU/RAM (R7, R8) 

**ID Assumption How to test** 

A1 The signs people describe really show up in typing and mouse data. 

A2 Team leads and HR need an anonymous team view. 

A3 People will follow task-order hints once the hints prove right.   
Volunteer data vs. a simple rule-based detector 

Feedback from team leads on the prototype Prototype test 

A4 Small anonymous groups can reveal a person. Set a minimum group size; check on test data 

A5 Switching keyboard language changes typing rhythm. 

**3.4 Changes to scope and requirements Decisions**   
Compare test data across layouts 

• **D1 (to discuss with supervisor):** compute the baseline and Z-scores on the device by default. Only anonymous team statistics are sent to the server. This changes the current design, which 

4  
sends 5-minute batches to the server. 

• **D2:** task reordering is only a suggestion. It never moves tasks by itself. 

• **D3:** BOND only measures computer work. Calls, reading and face-to-face work are stated limits. The main users stay office (IT) workers. 

**New requirements** 

R1 Show the user a tiredness trend compared with their own baseline. 

R2 Mark periods with very little input as “no data”. 

R3 No role, including admin, can see another person’s data. 

R4 Pause in one click. “Delete” removes all data, local and on the server. 

R5 Collect nothing before the user opts in. 

R6 Default advice is a daily summary. Pop-ups are off by default. Add snooze and a “do not disturb” mode. 

R7 Keep false alarms low. Report precision in the evaluation. 

R8 Keep agent CPU and RAM use low, and measure it in the evaluation. 

R9 Show team data only for groups large enough that no single person can be identified. 5