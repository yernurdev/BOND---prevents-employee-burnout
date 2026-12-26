package telemetry

import (
	"context"
	"errors"
	"time"

	"github.com/jackc/pgx/v5"
)

// The same limits as in src/ml/poc/config.py.
const (
	minUsableWindows = 12 // one hour of input, otherwise the day has too little data
	baselineDays     = 5  // FR-11
)

// Summary is one local day of one person. It has no risk level: that needs the baseline (FR-11, FR-13).
type Summary struct {
	Date      *Date      `json:"date"`       // nil: no data at all
	UpdatedAt *time.Time `json:"updated_at"` // when the last batch of the day came; nil: no data for this day

	ActiveMin         int            `json:"active_min"`
	SessionLengthsMin []int          `json:"session_lengths_min"`
	BreakLengthsMin   []int          `json:"break_lengths_min"`
	AfterHoursMin     int            `json:"after_hours_min"`
	CategoryMin       map[string]int `json:"category_min"` // nil: no data or turned off (FR-39)

	EnoughData  bool        `json:"enough_data"` // false: show the day as "insufficient data"
	Signals     Signals     `json:"signals"`
	Calibration Calibration `json:"calibration"`
}

// Signals are means over the usable windows: in working hours and with at least 30 active seconds (FR-10).
// nil: no data or turned off (FR-39).
type Signals struct {
	KeysPerMin            *float64 `json:"keys_per_min"`
	DwellMs               *float64 `json:"dwell_ms"`
	FlightMs              *float64 `json:"flight_ms"`
	CorrectionRate        *float64 `json:"correction_rate"`
	MouseSpeedPxS         *float64 `json:"mouse_speed_px_s"`
	MouseDirectionChanges *float64 `json:"mouse_direction_changes"`
	WindowSwitches        *float64 `json:"window_switches"`
}

// Calibration counts the earlier days with enough data. The dashboard shows "calibrating" while Days < DaysNeeded.
type Calibration struct {
	Days       int `json:"days"`
	DaysNeeded int `json:"days_needed"`
}

// Summary returns the given day, or the last day with data if date is nil.
func (s *Service) Summary(ctx context.Context, userID string, date *Date) (Summary, error) {
	sum := Summary{
		Date:              date,
		SessionLengthsMin: []int{},
		BreakLengthsMin:   []int{},
		Calibration:       Calibration{DaysNeeded: baselineDays},
	}
	if date == nil {
		var last *time.Time
		if err := s.pool.QueryRow(ctx, `SELECT max(day_date) FROM telemetry.batches WHERE pseudo_user_id = $1`,
			userID).Scan(&last); err != nil || last == nil {
			return sum, err
		}
		sum.Date = &Date{*last}
	}
	day := sum.Date.Time

	// The agent sends the day so far in every batch. The batch with the latest window has the final numbers;
	// received_at does not show it, because a batch kept offline can come after a newer one.
	err := s.pool.QueryRow(ctx, `
		SELECT session_lengths_min, break_lengths_min, after_hours_min, max(received_at) OVER ()
		FROM telemetry.batches b
		WHERE pseudo_user_id = $1 AND day_date = $2
		ORDER BY (SELECT max(window_start) FROM telemetry.windows w WHERE w.batch_id = b.batch_id) DESC NULLS LAST,
			received_at DESC
		LIMIT 1`, userID, day).
		Scan(&sum.SessionLengthsMin, &sum.BreakLengthsMin, &sum.AfterHoursMin, &sum.UpdatedAt)
	if err != nil && !errors.Is(err, pgx.ErrNoRows) {
		return sum, err
	}

	// The local day of a window is the day of its batch: window_start is in UTC.
	sig := &sum.Signals
	err = s.pool.QueryRow(ctx, `
		WITH w AS (
			SELECT w.*, NOT insufficient AND NOT outside_working_hours AS usable
			FROM telemetry.windows w JOIN telemetry.batches b USING (batch_id)
			WHERE b.pseudo_user_id = $1 AND b.day_date = $2
		)
		SELECT round(coalesce(sum(active_seconds), 0) / 60.0)::int,
			count(*) FILTER (WHERE usable) >= $3,
			avg(keys_per_min) FILTER (WHERE usable),
			avg(dwell_mean_ms) FILTER (WHERE usable),
			avg(flight_mean_ms) FILTER (WHERE usable),
			avg(correction_rate) FILTER (WHERE usable),
			avg(mouse_speed_px_s) FILTER (WHERE usable),
			avg(mouse_direction_changes) FILTER (WHERE usable)::float8,
			avg(window_switches) FILTER (WHERE usable)::float8,
			(SELECT jsonb_object_agg(key, minutes) FROM (
				SELECT key, sum(value::int) AS minutes FROM w, jsonb_each_text(category_minutes) GROUP BY key) c)
		FROM w`, userID, day, minUsableWindows).
		Scan(&sum.ActiveMin, &sum.EnoughData, &sig.KeysPerMin, &sig.DwellMs, &sig.FlightMs, &sig.CorrectionRate,
			&sig.MouseSpeedPxS, &sig.MouseDirectionChanges, &sig.WindowSwitches, &sum.CategoryMin)
	if err != nil {
		return sum, err
	}

	err = s.pool.QueryRow(ctx, `
		SELECT count(*) FROM (
			SELECT FROM telemetry.windows w JOIN telemetry.batches b USING (batch_id)
			WHERE b.pseudo_user_id = $1 AND b.day_date < $2 AND NOT insufficient AND NOT outside_working_hours
			GROUP BY b.day_date HAVING count(*) >= $3
			LIMIT $4) days`, userID, day, minUsableWindows, baselineDays).
		Scan(&sum.Calibration.Days)
	return sum, err
}
