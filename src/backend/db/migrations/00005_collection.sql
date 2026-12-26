-- +goose Up
ALTER TABLE gateway.users
    ADD COLUMN collection_stopped boolean NOT NULL DEFAULT false, -- the button on Your data
    ADD COLUMN agent_seen_at      timestamptz,
    ADD COLUMN agent_collecting   boolean NOT NULL DEFAULT false;

-- +goose Down
ALTER TABLE gateway.users
    DROP COLUMN collection_stopped,
    DROP COLUMN agent_seen_at,
    DROP COLUMN agent_collecting;
