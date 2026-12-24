# Telemetry Service

Go (pgx) service that reads batches from NATS, stores the windows and computes baselines, Z-scores and summaries.

Architecture: [section 3.5](../../../docs/architecture.md#35-telemetry-service-go-pgx). Database schema: `telemetry`.
