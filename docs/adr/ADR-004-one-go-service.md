# ADR-004: One Go service without NATS and gRPC for the midterm

**Status:** accepted; reviewed after MTR
**Related:** NFR-08, NFR-10, NFR-23, risks R5 and R10

## Context

The October design has three Go services, gRPC and NATS JetStream. The MVP is due at the end of week 4, two people have about 26 hours a week, and none of the services existed on 25 December.

## Alternatives

| Option | For | Against |
|---|---|---|
| Three services, gRPC, NATS | Services can be deployed and scaled separately; a queue keeps batches | Contracts, broker and three deployments before the first screen works |
| One Go service, PostgreSQL | One deployment, one set of tests; the first path works sooner | No queue: if the server is down, batches wait in the agent |


## Decision

One Go service with three packages: gateway, telemetry, tasks. Each package has its own PostgreSQL schema and does not read the tables of another. The ML Service stays separate, because it is in Python, and is called over REST/JSON.

## Consequences

A batch is stored before the server answers 202, and `batch_id` is unique, so NFR-10 holds without a queue as long as the agent keeps unsent batches. The batch schema and the privacy rules do not change. The packages can be split later along the same borders. No hours are planned for NATS and gRPC in this course.
