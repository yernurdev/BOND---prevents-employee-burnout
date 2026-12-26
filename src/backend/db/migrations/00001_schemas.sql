-- +goose Up
-- One schema per package (ADR-004). IF NOT EXISTS: databases from BURN-21 already have them.
CREATE SCHEMA IF NOT EXISTS gateway;
CREATE SCHEMA IF NOT EXISTS telemetry;
CREATE SCHEMA IF NOT EXISTS tasks;

-- +goose Down
DROP SCHEMA tasks;
DROP SCHEMA telemetry;
DROP SCHEMA gateway;
