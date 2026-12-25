# Supervisor feedback

Supervisor: Nursultan Khaimuldin Gazizovich.

Project: BOND. Team: Yernur Syrlibayev (SE-2427), Baktiyar Kuanysh (SE-2411). Collected after Pre-defense 1 in BURN-15.

## Full text

> The project demonstrates a strong level of preparation, supported by a literature review, user interviews, comparative analysis of existing solutions and technologies, well-defined requirements, system architecture, an interactive UI prototype, and a structured evaluation plan. The technical responsibilities are clearly distributed between team members. The project is relevant and technically challenging, with a well-justified approach to privacy and workload optimization. For the next stage, the team should prioritize implementation, resolve inconsistencies in the data privacy architecture, and validate the proposed fatigue detection methods using real user data. The submitted materials provide sufficient grounds for admission to the diploma project.

## How each comment is addressed

| Comment | What we did | What is left |
|---|---|---|
| "prioritize implementation" | Agent capture and 5-minute features are merged; the proof of concept with 16 tests is in `src/ml`; the plan has no Should items | MVP at the end of week 4 |
| "resolve inconsistencies in the data privacy architecture" | Six contradictions found and corrected (`privacy-data-flow.md`); ADR-002 | Confirmation of ADR-002 |
| "validate the proposed fatigue detection methods using real user data" | SWELL-KW check planned in week 7; pilot with a daily question in weeks 6–8 | Nothing has been tested on real data yet |

## Questions for the supervisor

1. May a server with data of real people run on a laptop, or do we need a data centre in Kazakhstan (NFR-26)?
2. Do you agree that the baseline is computed on the server in the MVP (ADR-002)?
3. Do you agree with one Go service without NATS and gRPC for the midterm (ADR-004)?
4. May FR-38 (pairing by code) become Should?
5. Which other national requirements apply?
6. May HR see the name of a person who asks for support (FR-41)?
