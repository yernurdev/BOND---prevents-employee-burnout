# AI Usage Log

This log describes how AI tools were used during the development of the BOND project and which parts of the work were reviewed and corrected by the team.

## 1. Previous AI Usage

| Period | Tool | Purpose | Parts of the Work |
|---|---|---|---|
| October – December 2026 | Claude | Help with documentation structure and wording | `docs/` |
| December 2026 | Claude | Grammar checking, literature review assistance and LaTeX formatting | PA1 report |
| December 2026 | Claude | Clarifying assignment requirements and reviewing the initial project plan | PA2 draft |

## 2. Session of 25 December 2026

Tool: Claude (Anthropic)

| # | Prompt / Task | Purpose | Result |
|---|---|---|---|
| 1 | Check our PA1 report | Find inconsistencies and missing information | Identified differences between references in the report and repository |
| 2 | Explain the PA2 assignment | Understand the required deliverables | Clarified the main requirements |
| 3 | Does the plan need to cover 10 weeks? | Understand project planning requirements | Clarified weekly planning expectations |
| 4 | Review our PA2 draft | Find missing sections | Identified missing ADRs, backlog and PoC documentation |
| 5 | Help improve the project schedule | Organize tasks and milestones | Suggested a weekly plan with midterm and endterm milestones |
| 6 | Review supervisor feedback | Identify necessary improvements | Helped organize feedback into actionable tasks |
| 7 | Help with documentation updates | Improve structure and consistency | Suggested corrections to requirements, diagrams and project documentation |
| 8 | Prepare the PA2 report in IEEE format | Improve report structure and formatting | Prepared a draft for team review |

### Main Areas Where AI Was Used

- Grammar and documentation improvements.
- Reviewing project requirements and identifying inconsistencies.
- Assistance with project planning and risk descriptions.
- Suggestions for architecture diagrams and documentation.
- Assistance with organizing the PA2 report.

### Team Decisions

- Use one Go service with PostgreSQL for the midterm MVP.
- Exclude NATS and gRPC from the initial implementation.
- Keep the report in IEEE format.
- Adjust the schedule according to the official course deadlines.
- Verify the proof of concept using executable code and tests.

### AI Mistakes and Corrections

- **Legal information:** AI provided an incorrect date regarding personal data storage requirements. The team checked the legal source and corrected it to 1 January 2016.
- **Project schedule:** The initial schedule placed PA4 in week 9. The team corrected it to week 8.
- **Report format:** The first version did not follow the IEEE two-column format, so it was revised.

### Experimental Results

AI helped organize and explain the experimental results. The experiments used generated data, not real employee data. Therefore, the results still need validation through the planned pilot.

All AI-assisted content must be checked and understood by the team before submission.