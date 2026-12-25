package telemetry

import (
	"context"
	"log/slog"
	"time"

	"github.com/jackc/pgx/v5"
)

// Batch has the fields of schemas/batch.v1.schema.json. A nil feature means that the signal
// is turned off (FR-39) or the window is outside working hours (FR-44).
type Batch struct {
	ID      string   `json:"batch_id"`
	UserID  string   `json:"pseudo_user_id"`
	Windows []Window `json:"windows"`
	Day     Day      `json:"day"`
}

type Window struct {
	Start                 time.Time      `json:"start"`
	ActiveSeconds         int            `json:"active_seconds"`
	Insufficient          bool           `json:"insufficient"`
	OutsideWorkingHours   bool           `json:"outside_working_hours"`
	KeysPerMin            *float64       `json:"keys_per_min"`
	DwellMs               *MeanVar       `json:"dwell_ms"`
	FlightMs              *MeanVar       `json:"flight_ms"`
	CorrectionRate        *float64       `json:"correction_rate"`
	MouseEventsPerMin     *float64       `json:"mouse_events_per_min"`
	MouseSpeedPxS         *float64       `json:"mouse_speed_px_s"`
	MouseDirectionChanges *int           `json:"mouse_direction_changes"`
	WindowSwitches        *int           `json:"window_switches"`
	CategoryMinutes       map[string]int `json:"category_minutes"`
}

type MeanVar struct {
	Mean float64 `json:"mean"`
	Var  float64 `json:"var"`
}

// columns returns the values for the two database columns, NULL when the feature is off.
func (m *MeanVar) columns() (mean, variance *float64) {
	if m == nil {
		return nil, nil
	}
	return &m.Mean, &m.Var
}

// Day is the summary of the user's local day so far (FR-07, FR-08).
type Day struct {
	Date              Date  `json:"date"`
	SessionLengthsMin []int `json:"session_lengths_min"`
	BreakLengthsMin   []int `json:"break_lengths_min"`
	AfterHoursMin     int   `json:"after_hours_min"`
}

// Date is a calendar date, "2026-10-23" in JSON.
type Date struct{ time.Time }

func (d *Date) UnmarshalJSON(b []byte) (err error) {
	d.Time, err = time.Parse(`"2006-01-02"`, string(b))
	return err
}

func (d Date) MarshalJSON() ([]byte, error) {
	return []byte(d.Format(`"2006-01-02"`)), nil
}

// SaveBatch stores the whole batch or nothing. It returns false and changes nothing
// if a batch with this ID is already stored (NFR-10).
func (s *Service) SaveBatch(ctx context.Context, b Batch) (saved bool, err error) {
	err = pgx.BeginFunc(ctx, s.pool, func(tx pgx.Tx) error {
		tag, err := tx.Exec(ctx, `INSERT INTO telemetry.batches
			(batch_id, pseudo_user_id, day_date, session_lengths_min, break_lengths_min, after_hours_min)
			VALUES ($1, $2, $3, $4, $5, $6) ON CONFLICT (batch_id) DO NOTHING`,
			b.ID, b.UserID, b.Day.Date.Time, b.Day.SessionLengthsMin, b.Day.BreakLengthsMin, b.Day.AfterHoursMin)
		if err != nil || tag.RowsAffected() == 0 {
			return err
		}
		saved = true
		return insertWindows(ctx, tx, b)
	})
	return saved && err == nil, err
}

// insertWindows keeps the first version of a window that came in two different batches,
// so its time is not counted twice.
func insertWindows(ctx context.Context, tx pgx.Tx, b Batch) error {
	var queue pgx.Batch
	for _, w := range b.Windows {
		dwellMean, dwellVar := w.DwellMs.columns()
		flightMean, flightVar := w.FlightMs.columns()
		queue.Queue(`INSERT INTO telemetry.windows
			(pseudo_user_id, window_start, batch_id, active_seconds, insufficient, outside_working_hours,
			 keys_per_min, dwell_mean_ms, dwell_var_ms2, flight_mean_ms, flight_var_ms2, correction_rate,
			 mouse_events_per_min, mouse_speed_px_s, mouse_direction_changes, window_switches, category_minutes)
			VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15, $16, $17)
			ON CONFLICT (pseudo_user_id, window_start) DO NOTHING`,
			b.UserID, w.Start, b.ID, w.ActiveSeconds, w.Insufficient, w.OutsideWorkingHours,
			w.KeysPerMin, dwellMean, dwellVar, flightMean, flightVar, w.CorrectionRate,
			w.MouseEventsPerMin, w.MouseSpeedPxS, w.MouseDirectionChanges, w.WindowSwitches, w.CategoryMinutes)
	}
	results := tx.SendBatch(ctx, &queue)
	defer results.Close()
	skipped := 0
	for range b.Windows {
		tag, err := results.Exec()
		if err != nil {
			return err
		}
		if tag.RowsAffected() == 0 {
			skipped++
		}
	}
	if skipped > 0 {
		slog.Warn("windows are already stored from another batch", "skipped", skipped)
	}
	return results.Close()
}
