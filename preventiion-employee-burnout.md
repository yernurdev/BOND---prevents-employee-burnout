# BOND Project Context: Instructions for the AI Agent

Project Name: BOND (AI service for burnout prevention and workload optimization based on indirect computer activity analysis).

Document Goal: Ensure a unified context, tone of voice, and product logic when generating project documentation, specifications, and analytical reports.

---

## 1. Project Essence (Elevator Pitch)

BOND is a system that protects IT specialists and knowledge workers from professional burnout. Unlike toxic monitoring systems (Bossware), BOND does not monitor *what* the employee is doing, but analyzes *how* they interact with the computer (typing rhythm, mouse micro-movements, window switching frequency).

The product detects cognitive fatigue early and helps plan tasks to preserve energy and the "Flow" state.

---

## 2. The Problem We Solve

- Burnout as an epidemic: Burnout is officially recognized by the WHO (ICD-11) as an occupational phenomenon. It leads to a drop in productivity and staff turnover, costing companies huge amounts of money.
- Inefficiency of current solutions: Periodic HR surveys are inaccurate (people hide stress) or delayed.
- Toxicity of competitors: Existing systems (e.g., Time Doctor, ActivTrak) record screens, take screenshots, and read private messages. This causes stress, destroys trust, and leads to the resignation of top specialists.

---

## 3. Our Solution and Innovation (Indirect Action Analysis)

We use the concept of Digital Phenotyping.

- How it works: A lightweight background agent on the PC collects only telemetry metadata:
  - key dwell time;
  - flight time between keystrokes;
  - backspace usage percentage;
  - cursor trajectory tortuosity;
  - active window switching frequency (context shift).
- Machine Learning: The ML model does not require manual tagging by the user. It first learns the personal norm (Baseline) of a specific person, and then looks for anomalies indicating cognitive fatigue or, conversely, a state of deep focus.
- Smart Allocation: Based on energy levels, the system suggests when it's best to take on a complex architectural task, and when to do routine code review or take a break.

---

## 4. Target Audience and Value Proposition

Documentation must clearly separate user roles:

| Role | Access | Value |
|------|--------|-------|
| Employee | Own detailed data | The main beneficiary. BOND is a private AI coach: they see their energy level, get rest recommendations, and protect their work-life balance. |
| Team Lead / Manager | Only aggregated and anonymized team data (risk traffic light) | Cannot view detailed statistics of a specific employee or read their screen. Goal: balance sprints and avoid overloading people. |
| HR / Administrator | Company health metrics | Tools for employee retention. |

---

## 5. Core Principles

> Critical for generating requirements and architecture.

When generating any documents (Use Cases, Requirements, Architecture, Comparisons), the agent must rely on the following pillars:

1. Privacy-by-Design
   - No screenshots.
   - No text reading (keyloggers are strictly prohibited).
   - Raw keystroke data is processed locally on the device; only aggregated mathematical scorings and Z-scores are sent to the server.
2. Employee-Centric
   - The product is created to help the worker, not to act as spyware for the employer.
   - The user has the right to pause data collection and delete their history.
3. Scientific Base
   - The project is based on Maslach's burnout theory and modern research on behavioral biometrics.

---

## 6. Context for the Current Project Phase (Pre-defense 1)

We are currently preparing documents for the first pre-defense of the diploma project. The agent must help write academically sound but practically applicable documents:
- Literature Review: Focus on papers from the last 5 years regarding machine learning in stress detection and behavioral biometrics.
- Existing Systems: Compare time trackers (RescueTime, Microsoft Viva Insights, Time Doctor), emphasizing their lack of focus on fatigue biometrics and privacy.
- Requirements & Architecture:
  - Strict non-functional requirements for data protection (GDPR compliance);
  - lightweight nature of the background agent;
  - microservice architecture (Golang backend, Python ML).