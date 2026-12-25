# Standards check

A full audit is not required by the course. We used the public overviews and previews of the standards, not the full texts.

## ISO/IEC/IEEE 29148:2018 (requirements)

| Guidance | How we applied it | Where | Result |
|---|---|---|---|
| A requirement is necessary and has a source | Every requirement names its source: proposal, study, product or interview | SRS, column Source | Applied |
| Unambiguous | FR-14 said "steady typing"; it now has limits | SRS, FR-14 | Fixed |
| Singular | NFR-25 joined four rules; it is split into a–d | SRS, NFR-25 | Fixed |
| Verifiable | Each Must requirement has an acceptance criterion and a test | SRS, Section 6 | Applied |
| Feasible | Must items are matched with hours; FR-38 moved to Should | Weekly plan | Applied |
| Traceable | Requirement → use case → test | SRS, Sections 4–7 | Applied |
| Separate stakeholder, system and software documents | One document is enough for two people | – | Not applied |

## ISO/IEC/IEEE 42010:2022 (architecture description)

| Guidance | How we applied it | Where | Result |
|---|---|---|---|
| Stakeholders and concerns | Employee: privacy. Team lead: load of the team. HR and administrator: trends, accounts. Developers: clear contracts | `architecture.md`, Section 2 | Applied |
| Views that answer the concerns | Context, use cases, components with trust boundaries, sequence, deployment, data model | `diagrams/` | Applied |
| Consistency between views | Six contradictions about privacy found and corrected | `privacy-data-flow.md` | Fixed |
| Decisions with reasons | Four decision records with alternatives | `docs/adr` | Applied |
| Formal viewpoint and model-kind definitions | Common UML diagrams are known to all readers | – | Not applied |

## National requirements

See [`privacy-data-flow.md`](privacy-data-flow.md), section *Kazakhstan law*. They wait for confirmation by the supervisor.
