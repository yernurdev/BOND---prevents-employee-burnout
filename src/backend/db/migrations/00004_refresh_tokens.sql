-- +goose Up
CREATE TABLE gateway.refresh_tokens (
    token_hash bytea PRIMARY KEY, -- sha256, the token itself is never stored
    user_id    uuid NOT NULL REFERENCES gateway.users (id) ON DELETE CASCADE,
    expires_at timestamptz NOT NULL
);

CREATE INDEX refresh_tokens_user_id_idx ON gateway.refresh_tokens (user_id);

-- +goose Down
DROP TABLE gateway.refresh_tokens;
