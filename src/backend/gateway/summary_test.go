package gateway

import (
	"context"
	"encoding/json"
	"fmt"
	"math"
	"reflect"
	"testing"
	"time"

	"github.com/google/uuid"
	"github.com/jackc/pgx/v5/pgxpool"

	"github.com/yernurdev/bond/src/backend/telemetry"
)

const otherID = "u_4d7e1f60a2b8"

func ptr[T any](v T) *T { return &v }

func near(p *float64, v float64) bool { return p != nil && math.Abs(*p-v) < 1e-9 }

func day(s string) telemetry.Date {
	t, err := time.Parse(time.DateOnly, s)
	if err != nil {
		panic(err)
	}
	return telemetry.Date{Time: t}
}

// usable returns n windows in a row, in working hours and with enough input.
func usable(start string, n int, keysPerMin float64) []telemetry.Window {
	at, err := time.Parse(time.RFC3339, start)
	if err != nil {
		panic(err)
	}
	ws := make([]telemetry.Window, n)
	for i := range ws {
		ws[i] = telemetry.Window{Start: at.Add(time.Duration(i) * 5 * time.Minute), ActiveSeconds: 240, KeysPerMin: &keysPerMin}
	}
	return ws
}

func save(t *testing.T, pool *pgxpool.Pool, userID string, d telemetry.Day, windows ...telemetry.Window) {
	t.Helper()
	if d.SessionLengthsMin == nil {
		d.SessionLengthsMin, d.BreakLengthsMin = []int{}, []int{}
	}
	ok, err := telemetry.New(pool).SaveBatch(context.Background(),
		telemetry.Batch{ID: uuid.NewString(), UserID: userID, Windows: windows, Day: d})
	if err != nil || !ok {
		t.Fatalf("save: %v, %v", ok, err)
	}
}

// summaryOf calls the endpoint as the given user.
func summaryOf(t *testing.T, pool *pgxpool.Pool, userID, query string) (telemetry.Summary, string) {
	t.Helper()
	g := New(testConfig, pool, telemetry.New(pool), nil)
	token, err := g.newToken(userID, "employee", time.Now())
	if err != nil {
		t.Fatal(err)
	}
	w := send(g.Handler(), "GET", "/api/v1/me/summary"+query, "", "Authorization", "Bearer "+token)
	var s telemetry.Summary
	if err := json.Unmarshal(w.Body.Bytes(), &s); err != nil || w.Code != 200 {
		t.Fatalf("%d %s (%v)", w.Code, w.Body, err)
	}
	return s, w.Body.String()
}

func TestSummaryWithoutData(t *testing.T) {
	t.Parallel()
	pool := migratedDB(t)
	const rest = `,"updated_at":null,"active_min":0,"session_lengths_min":[],"break_lengths_min":[],"after_hours_min":0,` +
		`"category_min":null,"enough_data":false,"signals":{"keys_per_min":null,"dwell_ms":null,"flight_ms":null,` +
		`"correction_rate":null,"mouse_speed_px_s":null,"mouse_direction_changes":null,"window_switches":null},` +
		`"calibration":{"days":0,"days_needed":5}}`
	if _, body := summaryOf(t, pool, exampleID, ""); body != `{"date":null`+rest {
		t.Errorf("new user: %s", body)
	}
	if _, body := summaryOf(t, pool, exampleID, "?date=2026-10-23"); body != `{"date":"2026-10-23"`+rest {
		t.Errorf("empty day: %s", body)
	}
}

func TestSummaryBadDate(t *testing.T) {
	g := New(testConfig, lazyPool(t), telemetry.New(lazyPool(t)), nil)
	token, err := g.newToken(exampleID, "employee", time.Now())
	if err != nil {
		t.Fatal(err)
	}
	for _, date := range []string{"", "today", "2026-02-31", "2026-10-23T00:00:00Z"} {
		want(t, date, send(g.Handler(), "GET", "/api/v1/me/summary?date="+date, "", "Authorization", "Bearer "+token),
			400, `{"error":"invalid_date"}`)
	}
}

func TestSummaryNumbers(t *testing.T) {
	t.Parallel()
	pool := migratedDB(t)
	d := telemetry.Day{Date: day("2026-10-23"), SessionLengthsMin: []int{50, 30}, BreakLengthsMin: []int{10}, AfterHoursMin: 20} // FR-07, FR-08
	at := day("2026-10-23").Time
	save(t, pool, exampleID, d,
		telemetry.Window{Start: at.Add(10 * time.Hour), ActiveSeconds: 200, KeysPerMin: ptr(40.0),
			DwellMs: &telemetry.MeanVar{Mean: 90}, FlightMs: &telemetry.MeanVar{Mean: 200}, CorrectionRate: ptr(0.1),
			MouseSpeedPxS: ptr(400.0), MouseDirectionChanges: ptr(30), WindowSwitches: ptr(5),
			CategoryMinutes: map[string]int{"Development": 4, "Browser": 1}},
		telemetry.Window{Start: at.Add(11 * time.Hour), ActiveSeconds: 100, KeysPerMin: ptr(60.0),
			DwellMs: &telemetry.MeanVar{Mean: 100}, FlightMs: &telemetry.MeanVar{Mean: 220}, CorrectionRate: ptr(0.2),
			MouseSpeedPxS: ptr(500.0), MouseDirectionChanges: ptr(35), WindowSwitches: ptr(8),
			CategoryMinutes: map[string]int{"Development": 3}},
		// Both count as active time, but not in the means (FR-10, FR-44).
		telemetry.Window{Start: at.Add(12 * time.Hour), ActiveSeconds: 20, Insufficient: true, KeysPerMin: ptr(900.0)},
		telemetry.Window{Start: at.Add(20 * time.Hour), ActiveSeconds: 280, OutsideWorkingHours: true},
	)
	save(t, pool, otherID, telemetry.Day{Date: day("2026-10-24")}, usable("2026-10-23T10:00:00Z", 20, 500)...)

	s, _ := summaryOf(t, pool, exampleID, "")
	if s.Date == nil || !s.Date.Equal(at) || s.UpdatedAt == nil {
		t.Errorf("date %v, updated_at %v: another user's day must not count", s.Date, s.UpdatedAt)
	}
	if s.ActiveMin != 10 || s.AfterHoursMin != 20 || s.EnoughData ||
		!reflect.DeepEqual(s.SessionLengthsMin, []int{50, 30}) || !reflect.DeepEqual(s.BreakLengthsMin, []int{10}) ||
		!reflect.DeepEqual(s.CategoryMin, map[string]int{"Development": 7, "Browser": 1}) {
		t.Errorf("numbers: %+v", s)
	}
	g := s.Signals
	if !near(g.KeysPerMin, 50) || !near(g.DwellMs, 95) || !near(g.FlightMs, 210) || !near(g.CorrectionRate, 0.15) ||
		!near(g.MouseSpeedPxS, 450) || !near(g.MouseDirectionChanges, 32.5) || !near(g.WindowSwitches, 6.5) {
		b, _ := json.Marshal(g)
		t.Errorf("signals: %s", b)
	}
}

// A batch that waited offline comes last but has older numbers.
func TestSummaryTakesTheLatestState(t *testing.T) {
	t.Parallel()
	pool := migratedDB(t)
	d := telemetry.Day{Date: day("2026-10-23"), SessionLengthsMin: []int{90}, BreakLengthsMin: []int{}, AfterHoursMin: 15}
	save(t, pool, exampleID, d, usable("2026-10-23T12:00:00Z", 1, 50)...)
	d.SessionLengthsMin, d.AfterHoursMin = []int{30}, 0
	save(t, pool, exampleID, d, usable("2026-10-23T11:00:00Z", 1, 70)...)

	s, _ := summaryOf(t, pool, exampleID, "")
	if !reflect.DeepEqual(s.SessionLengthsMin, []int{90}) || s.AfterHoursMin != 15 {
		t.Errorf("the older batch won: %+v", s)
	}
	if s.ActiveMin != 8 || !near(s.Signals.KeysPerMin, 60) {
		t.Errorf("the windows of both batches must count: %+v", s)
	}
}

// 23 October 02:00 in Kazakhstan is 22 October 21:00 in UTC.
func TestSummaryUsesTheLocalDay(t *testing.T) {
	t.Parallel()
	pool := migratedDB(t)
	save(t, pool, exampleID, telemetry.Day{Date: day("2026-10-23")}, usable("2026-10-22T21:00:00Z", 1, 50)...)
	if s, _ := summaryOf(t, pool, exampleID, "?date=2026-10-23"); s.ActiveMin != 4 {
		t.Errorf("local day: %+v", s)
	}
	if s, _ := summaryOf(t, pool, exampleID, "?date=2026-10-22"); s.ActiveMin != 0 || s.UpdatedAt != nil {
		t.Errorf("UTC day: %+v", s)
	}
}

func TestCalibration(t *testing.T) {
	t.Parallel()
	pool := migratedDB(t)
	for d := 1; d <= 7; d++ {
		n := 12
		if d == 3 {
			n = 11 // too little data: not a day of the baseline
		}
		date := fmt.Sprintf("2026-10-%02d", d)
		save(t, pool, exampleID, telemetry.Day{Date: day(date)}, usable(date+"T06:00:00Z", n, 50)...)
	}
	for date, wantDays := range map[string]int{"2026-10-01": 0, "2026-10-03": 2, "2026-10-04": 2, "2026-10-07": 5, "2026-10-20": 5} {
		s, _ := summaryOf(t, pool, exampleID, "?date="+date)
		if s.Calibration != (telemetry.Calibration{Days: wantDays, DaysNeeded: 5}) {
			t.Errorf("%s: %+v, want %d days", date, s.Calibration, wantDays)
		}
		if enough := date != "2026-10-03" && date != "2026-10-20"; s.EnoughData != enough {
			t.Errorf("%s: enough_data %v, want %v", date, s.EnoughData, enough)
		}
	}
}
