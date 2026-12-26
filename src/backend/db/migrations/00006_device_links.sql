-- +goose Up
-- An agent waits here until somebody presses Agree in the dashboard.
CREATE TABLE gateway.device_links (
    secret_hash     bytea PRIMARY KEY, -- sha256, only the agent knows the secret
    code            text NOT NULL UNIQUE, -- goes to the browser
    os              text NOT NULL CHECK (os IN ('windows', 'macos')),
    consent_version integer NOT NULL,
    user_id         uuid REFERENCES gateway.users (id) ON DELETE CASCADE, -- set by Agree
    expires_at      timestamptz NOT NULL
);

-- +goose Down
DROP TABLE gateway.device_links;
