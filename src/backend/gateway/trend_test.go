package gateway

import (
	"encoding/json"
	"testing"
	"time"

	"github.com/jackc/pgx/v5/pgxpool"

	"github.com/yernurdev/bond/src/backend/telemetry"
)

func getJSON(t *testing.T, pool *pgxpool.Pool, path string, into any) {
	t.Helper()
	g := New(testConfig, pool, telemetry.New(pool), nil)
	token, err := g.newToken(exampleID, "employee", time.Now())
	if err != nil {
		t.Fatal(err)
	}
	w := send(g.Handler(), "GET", path, "", "Authorization", "Bearer "+token)
	if err := json.Unmarshal(w.Body.Bytes(), into); err != nil || w.Code != 200 {
		t.Fatalf("%d %s (%v)", w.Code, w.Body, err)
	}
}

func TestTrend(t *testing.T) {
	t.Parallel()
	pool := migratedDB(t)
	save(t, pool, exampleID, telemetry.Day{Date: day("2026-10-20")}, usable("2026-10-20T06:00:00Z", 12, 50)...)
	save(t, pool, exampleID, telemetry.Day{Date: day("2026-10-22")}, usable("2026-10-22T06:00:00Z", 3, 70)...)
	// the later batch has the final sessions of the day
	save(t, pool, exampleID, telemetry.Day{Date: day("2026-10-22"), SessionLengthsMin: []int{15, 5}, BreakLengthsMin: []int{45}},
		usable("2026-10-22T07:00:00Z", 1, 90)...)
	save(t, pool, exampleID, telemetry.Day{Date: day("2026-10-23")}, usable("2026-10-23T06:00:00Z", 1, 1)...)
	save(t, pool, otherID, telemetry.Day{Date: day("2026-10-21")}, usable("2026-10-21T06:00:00Z", 20, 500)...)

	var got struct{ Days []telemetry.TrendDay }
	getJSON(t, pool, "/api/v1/me/trend?to=2026-10-22&days=3", &got)
	if len(got.Days) != 2 {
		t.Fatalf("days: %+v", got.Days)
	}
	first, second := got.Days[0], got.Days[1]
	if !first.EnoughData || first.ActiveMin != 48 || !near(first.Signals.KeysPerMin, 50) || first.Signals.DwellMs != nil {
		t.Errorf("first: %+v", first)
	}
	if second.EnoughData || !near(second.Signals.KeysPerMin, 75) || len(second.SessionLengthsMin) != 2 || second.BreakLengthsMin[0] != 45 {
		t.Errorf("second: %+v", second)
	}

	getJSON(t, pool, "/api/v1/me/trend?to=2026-10-22&days=2", &got)
	if len(got.Days) != 1 {
		t.Errorf("2 days: %+v", got.Days)
	}
}

func TestWindows(t *testing.T) {
	t.Parallel()
	pool := migratedDB(t)
	save(t, pool, exampleID, telemetry.Day{Date: day("2026-10-23")}, usable("2026-10-22T20:00:00Z", 2, 50)...)
	save(t, pool, otherID, telemetry.Day{Date: day("2026-10-23")}, usable("2026-10-23T06:00:00Z", 5, 500)...)
	var got struct {
		Windows []map[string]any
	}
	getJSON(t, pool, "/api/v1/me/windows?date=2026-10-23", &got)
	if len(got.Windows) != 2 || got.Windows[1]["start"] != "2026-10-22T20:05:00Z" ||
		got.Windows[0]["keys_per_min"] != 50.0 || got.Windows[0]["active_seconds"] != 240.0 {
		t.Errorf("%+v", got.Windows)
	}
	getJSON(t, pool, "/api/v1/me/windows?date=2026-01-01", &got)
	if got.Windows == nil || len(got.Windows) != 0 {
		t.Errorf("empty day: %+v", got.Windows)
	}
}

func TestTrendBadParameters(t *testing.T) {
	g := New(testConfig, lazyPool(t), telemetry.New(lazyPool(t)), nil)
	token, err := g.newToken(exampleID, "employee", time.Now())
	if err != nil {
		t.Fatal(err)
	}
	for path, code := range map[string]string{
		"trend":                         "invalid_date",
		"trend?to=2026-02-31":           "invalid_date",
		"trend?to=2026-10-23&days=0":    "invalid_days",
		"trend?to=2026-10-23&days=91":   "invalid_days",
		"trend?to=2026-10-23&days=week": "invalid_days",
		"windows":                       "invalid_date",
	} {
		want(t, path, send(g.Handler(), "GET", "/api/v1/me/"+path, "", "Authorization", "Bearer "+token),
			400, `{"error":"`+code+`"}`)
		if w := send(g.Handler(), "GET", "/api/v1/me/"+path, ""); w.Code != 401 {
			t.Errorf("%s without a token: %d", path, w.Code)
		}
	}
}
