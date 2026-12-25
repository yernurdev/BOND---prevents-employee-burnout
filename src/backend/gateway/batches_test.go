package gateway

import (
	"bytes"
	"context"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"sync"
	"testing"
	"time"

	"github.com/jackc/pgx/v5/pgxpool"

	"github.com/yernurdev/bond/src/backend/db"
	"github.com/yernurdev/bond/src/backend/db/dbtest"
	"github.com/yernurdev/bond/src/backend/telemetry"
)

const (
	schemas   = "../../../schemas/"
	exampleID = "u_8f3a2b1c9d0e" // the user of the example batches
)

func read(t *testing.T, path string) string {
	t.Helper()
	b, err := os.ReadFile(path)
	if err != nil {
		t.Fatal(err)
	}
	return string(b)
}

func examples(t *testing.T, kind string) []string {
	t.Helper()
	files, err := filepath.Glob(schemas + "examples/batch/" + kind + "/*.json")
	if err != nil || len(files) == 0 {
		t.Fatalf("no %s examples: %v", kind, err)
	}
	return files
}

// edit replaces a part of the typical example batch.
func edit(t *testing.T, pairs ...string) string {
	t.Helper()
	s := read(t, schemas+"examples/batch/valid/01-typical-one-window.json")
	for i := 0; i < len(pairs); i += 2 {
		if !strings.Contains(s, pairs[i]) {
			t.Fatalf("the example has no %s", pairs[i])
		}
		s = strings.Replace(s, pairs[i], pairs[i+1], 1)
	}
	return s
}

// batchSender returns a function that sends a batch as the given user.
func batchSender(t *testing.T, pool *pgxpool.Pool, userID string) func(body string) *httptest.ResponseRecorder {
	t.Helper()
	g := New(testConfig, pool, telemetry.New(pool), nil)
	token, err := g.newToken(userID, "employee", time.Now())
	if err != nil {
		t.Fatal(err)
	}
	h := g.Handler()
	return func(body string) *httptest.ResponseRecorder {
		return send(h, "POST", "/api/v1/batches", body, "Authorization", "Bearer "+token)
	}
}

func lazyPool(t *testing.T) *pgxpool.Pool {
	t.Helper()
	pool, err := pgxpool.New(context.Background(), noDB)
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(pool.Close)
	return pool
}

func migratedDB(t *testing.T) *pgxpool.Pool {
	t.Helper()
	pool := dbtest.New(t)
	if _, err := db.Migrate(context.Background(), pool); err != nil {
		t.Fatal(err)
	}
	return pool
}

func wantCount(t *testing.T, pool *pgxpool.Pool, sql string, n int) {
	t.Helper()
	var got int
	if err := pool.QueryRow(context.Background(), "SELECT count(*) FROM telemetry."+sql).Scan(&got); err != nil || got != n {
		t.Errorf("%s: got %d rows, want %d (%v)", sql, got, n, err)
	}
}

func TestSchemaCopy(t *testing.T) {
	lf := func(b []byte) []byte { return bytes.ReplaceAll(b, []byte("\r\n"), []byte("\n")) } // Git on Windows
	if !bytes.Equal(lf(batchSchemaJSON), lf([]byte(read(t, schemas+"batch.v1.schema.json")))) {
		t.Error("run: cp schemas/batch.v1.schema.json src/backend/gateway/")
	}
}

func TestInvalidBatches(t *testing.T) {
	post := batchSender(t, lazyPool(t), exampleID)
	const invalid = `{"error":"invalid_batch"}`
	for _, path := range examples(t, "invalid") {
		want(t, filepath.Base(path), post(read(t, path)), 400, invalid)
	}
	for name, body := range map[string]string{
		"empty":                  "",
		"not JSON":               "{",
		"two documents":          edit(t) + edit(t),
		"too large":              edit(t) + strings.Repeat(" ", maxBatchBytes),
		"huge number":            edit(t, "58.2", "1e999999999"),
		"date does not exist":    edit(t, `"date": "2026-10-23"`, `"date": "2026-02-31"`),
		"window on another day":  edit(t, "2026-10-23T10:05:00Z", "2026-10-25T10:05:00Z"),
		"start does not exist":   edit(t, "2026-10-23T10:05:00Z", "2026-02-31T10:05:00Z"),
		"unknown repeated field": edit(t, `"schema_version": 1`, `"schema_version": 1, "text": "a", "text": "b"`),
	} {
		want(t, name, post(body), 400, invalid)
	}
}

// The valid batches pass every check and stop only at the database, which is down here.
func TestValidBatchesPassTheChecks(t *testing.T) {
	post := batchSender(t, lazyPool(t), exampleID)
	for _, path := range examples(t, "valid") {
		want(t, filepath.Base(path), post(read(t, path)), 503, `{"error":"database_unavailable"}`)
	}
	other := batchSender(t, lazyPool(t), "u_4d7e1f60a2b8")
	want(t, "batch of another user", other(edit(t)), 403, `{"error":"not_your_batch"}`)
}

func TestOnLocalDay(t *testing.T) {
	date := time.Date(2026, 10, 23, 0, 0, 0, 0, time.UTC)
	for start, ok := range map[string]bool{
		"2026-10-22T09:55:00Z": false,
		"2026-10-22T10:00:00Z": true, // 00:00 in UTC+14
		"2026-10-22T19:00:00Z": true, // 00:00 in Kazakhstan
		"2026-10-24T11:55:00Z": true, // 23:55 in UTC-12
		"2026-10-24T12:00:00Z": false,
	} {
		at, err := time.Parse(time.RFC3339, start)
		if err != nil {
			t.Fatal(err)
		}
		if onLocalDay(at, date) != ok {
			t.Errorf("%s: want %v", start, ok)
		}
	}
}

func TestBatchIsSavedOnce(t *testing.T) {
	pool := migratedDB(t)
	post := batchSender(t, pool, exampleID)

	// The agent can send the same batch again before the first answer.
	var wg sync.WaitGroup
	var mu sync.Mutex
	answers := map[string]int{}
	for range 5 {
		wg.Go(func() {
			w := post(edit(t))
			mu.Lock()
			defer mu.Unlock()
			if w.Code != http.StatusAccepted {
				t.Errorf("got %d %s", w.Code, w.Body)
			}
			answers[w.Body.String()]++
		})
	}
	wg.Wait()
	if answers[`{"status":"saved"}`] != 1 || answers[`{"status":"duplicate"}`] != 4 {
		t.Errorf("answers: %v", answers)
	}
	wantCount(t, pool, "batches", 1)
	wantCount(t, pool, `windows WHERE pseudo_user_id = 'u_8f3a2b1c9d0e' AND window_start = '2026-10-23T10:05:00Z'
		AND active_seconds = 241 AND NOT insufficient AND NOT outside_working_hours AND keys_per_min = 58.2
		AND dwell_mean_ms = 96.1 AND dwell_var_ms2 = 210.4 AND flight_mean_ms = 204.7 AND flight_var_ms2 = 1830.2
		AND correction_rate = 0.083 AND mouse_events_per_min = 140.5 AND mouse_speed_px_s = 412
		AND mouse_direction_changes = 37 AND window_switches = 6
		AND category_minutes = '{"Development": 4, "Communication": 1}'`, 1)
	wantCount(t, pool, `batches WHERE day_date = '2026-10-23' AND session_lengths_min = '{50,30}'
		AND break_lengths_min = '{10}' AND after_hours_min = 0`, 1)

	// Another batch repeats a stored window with other values: the first version stays.
	want(t, "same window", post(edit(t, "0b7f6c1e", "1b7f6c1e", "58.2", "99")), 202, `{"status":"saved"}`)
	wantCount(t, pool, "batches", 2)
	wantCount(t, pool, "windows WHERE keys_per_min = 58.2", 1)
	wantCount(t, pool, "windows", 1)
}

func TestValidExamplesAreSaved(t *testing.T) {
	for _, path := range examples(t, "valid") {
		t.Run(filepath.Base(path), func(t *testing.T) {
			t.Parallel()
			pool := migratedDB(t)
			body := read(t, path)
			want(t, "send", batchSender(t, pool, exampleID)(body), 202, `{"status":"saved"}`)
			wantCount(t, pool, "windows", strings.Count(body, `"start"`))
			// A feature that is off must be NULL, not the JSON value null.
			wantCount(t, pool, "windows WHERE category_minutes = 'null'", 0)
		})
	}
}

// A repeated key must not bring data past the schema check.
func TestRepeatedKey(t *testing.T) {
	pool := migratedDB(t)
	body := edit(t, `"category_minutes": {`, `"category_minutes": {"secret.exe": 1}, "category_minutes": {`)
	want(t, "send", batchSender(t, pool, exampleID)(body), 202, `{"status":"saved"}`)
	wantCount(t, pool, "windows WHERE category_minutes ? 'secret.exe'", 0)
}
