package telemetry

import (
	"context"
	"time"

	"github.com/jackc/pgx/v5"
)

type TrendDay struct {
	Date              Date    `json:"date"`
	ActiveMin         int     `json:"active_min"`
	SessionLengthsMin []int   `json:"session_lengths_min"`
	BreakLengthsMin   []int   `json:"break_lengths_min"`
	EnoughData        bool    `json:"enough_data"`
	Signals           Signals `json:"signals"`
}

// Trend returns the days that have data, oldest first. to is included.
func (s *Service) Trend(ctx context.Context, userID string, to Date, days int) ([]TrendDay, error) {
	rows, err := s.pool.Query(ctx, `
		WITH b AS (
			SELECT * FROM telemetry.batches
			WHERE pseudo_user_id = $1 AND day_date > $2::date - $3::int AND day_date <= $2::date
		), last AS (
			SELECT DISTINCT ON (day_date) day_date, session_lengths_min, break_lengths_min
			FROM b LEFT JOIN telemetry.windows w USING (batch_id)
			ORDER BY day_date, w.window_start DESC NULLS LAST, received_at DESC
		), w AS (
			SELECT b.day_date, w.*, NOT insufficient AND NOT outside_working_hours AS usable
			FROM telemetry.windows w JOIN b USING (batch_id)
		)
		SELECT last.day_date, last.session_lengths_min, last.break_lengths_min,
			round(coalesce(sum(active_seconds), 0) / 60.0)::int,
			count(*) FILTER (WHERE usable) >= $4,
			avg(keys_per_min) FILTER (WHERE usable),
			avg(dwell_mean_ms) FILTER (WHERE usable),
			avg(flight_mean_ms) FILTER (WHERE usable),
			avg(correction_rate) FILTER (WHERE usable),
			avg(mouse_speed_px_s) FILTER (WHERE usable),
			avg(mouse_direction_changes) FILTER (WHERE usable)::float8,
			avg(window_switches) FILTER (WHERE usable)::float8
		FROM last LEFT JOIN w USING (day_date)
		GROUP BY 1, 2, 3 ORDER BY 1`, userID, to.Time, days, minUsableWindows)
	if err != nil {
		return nil, err
	}
	return pgx.AppendRows([]TrendDay{}, rows, func(row pgx.CollectableRow) (d TrendDay, err error) {
		sig := &d.Signals
		err = row.Scan(&d.Date.Time, &d.SessionLengthsMin, &d.BreakLengthsMin, &d.ActiveMin, &d.EnoughData,
			&sig.KeysPerMin, &sig.DwellMs, &sig.FlightMs, &sig.CorrectionRate,
			&sig.MouseSpeedPxS, &sig.MouseDirectionChanges, &sig.WindowSwitches)
		return d, err
	})
}

type DayWindow struct {
	Start         time.Time `json:"start"`
	ActiveSeconds int       `json:"active_seconds"`
	Insufficient  bool      `json:"insufficient"`
	Signals
}

// Windows returns the 5-minute windows of one local day.
func (s *Service) Windows(ctx context.Context, userID string, day Date) ([]DayWindow, error) {
	rows, err := s.pool.Query(ctx, `
		SELECT window_start, active_seconds, insufficient, keys_per_min, dwell_mean_ms, flight_mean_ms,
			correction_rate, mouse_speed_px_s, mouse_direction_changes::float8, window_switches::float8
		FROM telemetry.windows w JOIN telemetry.batches b USING (batch_id)
		WHERE b.pseudo_user_id = $1 AND b.day_date = $2
		ORDER BY window_start`, userID, day.Time)
	if err != nil {
		return nil, err
	}
	return pgx.AppendRows([]DayWindow{}, rows, func(row pgx.CollectableRow) (w DayWindow, err error) {
		err = row.Scan(&w.Start, &w.ActiveSeconds, &w.Insufficient, &w.KeysPerMin, &w.DwellMs, &w.FlightMs,
			&w.CorrectionRate, &w.MouseSpeedPxS, &w.MouseDirectionChanges, &w.WindowSwitches)
		w.Start = w.Start.UTC()
		return w, err
	})
}
