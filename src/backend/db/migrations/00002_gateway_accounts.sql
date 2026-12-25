-- +goose Up
CREATE TABLE gateway.teams (
    id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    name       text NOT NULL UNIQUE,
    department text NOT NULL
);

-- The only table that links a person to a pseudonymous ID (NFR-04).
CREATE TABLE gateway.users (
    id             uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    email          text NOT NULL,
    password_hash  text NOT NULL, -- bcrypt (NFR-13)
    role           text NOT NULL CHECK (role IN ('employee', 'manager', 'hr_admin')),
    team_id        uuid REFERENCES gateway.teams (id) ON DELETE SET NULL,
    -- Random, not derived from id or email. Same format as in schemas/batch.v1.schema.json.
    pseudo_user_id text NOT NULL UNIQUE
        DEFAULT 'u_' || replace(gen_random_uuid()::text, '-', '')
        CHECK (pseudo_user_id ~ '^u_[0-9a-f]{8,64}$'),
    created_at     timestamptz NOT NULL DEFAULT now()
);

-- One account per address, whatever the letter case.
CREATE UNIQUE INDEX users_email_key ON gateway.users (lower(email));
CREATE INDEX users_team_id_idx ON gateway.users (team_id);

CREATE TABLE gateway.devices (
    id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id    uuid NOT NULL REFERENCES gateway.users (id) ON DELETE CASCADE,
    token_hash text NOT NULL UNIQUE, -- the token itself is never stored
    os         text NOT NULL CHECK (os IN ('windows', 'macos')),
    paired_at  timestamptz NOT NULL DEFAULT now(),
    last_seen  timestamptz,
    revoked_at timestamptz
);

CREATE INDEX devices_user_id_idx ON gateway.devices (user_id);

-- +goose Down
DROP TABLE gateway.devices;
DROP TABLE gateway.users;
DROP TABLE gateway.teams;
