-- +goose Up
-- pseudo_user_id has no foreign key to gateway.users on purpose: a package does not use
-- the tables of another one (ADR-004), and no name is reachable from here (NFR-04).

-- One row per received batch. The primary key makes a repeated batch_id fail (NFR-10).
CREATE TABLE telemetry.batches (
    batch_id            uuid PRIMARY KEY,
    pseudo_user_id      text NOT NULL CHECK (pseudo_user_id ~ '^u_[0-9a-f]{8,64}$'),
    received_at         timestamptz NOT NULL DEFAULT now(),
    -- The "day" object: summary of the user's local day so far (FR-07, FR-08).
    day_date            date NOT NULL,
    session_lengths_min integer[] NOT NULL,
    break_lengths_min   integer[] NOT NULL,
    after_hours_min     integer NOT NULL CHECK (after_hours_min BETWEEN 0 AND 1440)
);

CREATE INDEX batches_user_day_idx ON telemetry.batches (pseudo_user_id, day_date);

-- 5-minute windows. NULL in a feature: the signal is turned off (FR-39) or outside working hours (FR-44).
CREATE TABLE telemetry.windows (
    pseudo_user_id          text NOT NULL CHECK (pseudo_user_id ~ '^u_[0-9a-f]{8,64}$'),
    window_start            timestamptz NOT NULL
        CHECK (date_bin('5 minutes', window_start, '2000-01-01 00:00:00+00') = window_start),
    batch_id                uuid NOT NULL REFERENCES telemetry.batches (batch_id) ON DELETE CASCADE,
    active_seconds          integer NOT NULL CHECK (active_seconds BETWEEN 0 AND 300),
    insufficient            boolean NOT NULL,
    outside_working_hours   boolean NOT NULL,
    keys_per_min            double precision,
    dwell_mean_ms           double precision,
    dwell_var_ms2           double precision,
    flight_mean_ms          double precision,
    flight_var_ms2          double precision,
    correction_rate         double precision,
    mouse_events_per_min    double precision,
    mouse_speed_px_s        double precision,
    mouse_direction_changes integer,
    window_switches         integer,
    category_minutes        jsonb,

    PRIMARY KEY (pseudo_user_id, window_start),

    CONSTRAINT windows_insufficient_check CHECK (insufficient = (active_seconds < 30)), -- FR-10
    CONSTRAINT windows_outside_hours_check CHECK ( -- FR-44: only active time is kept
        NOT outside_working_hours OR num_nonnulls(
            keys_per_min, dwell_mean_ms, dwell_var_ms2, flight_mean_ms, flight_var_ms2,
            correction_rate, mouse_events_per_min, mouse_speed_px_s, mouse_direction_changes,
            window_switches, category_minutes) = 0
    )
);

CREATE INDEX windows_batch_id_idx ON telemetry.windows (batch_id);

-- +goose Down
DROP TABLE telemetry.windows;
DROP TABLE telemetry.batches;
