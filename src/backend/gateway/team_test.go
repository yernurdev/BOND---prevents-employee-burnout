package gateway

import (
	"context"
	"encoding/json"
	"strings"
	"testing"
	"time"

	"github.com/yernurdev/bond/src/backend/db"
	"github.com/yernurdev/bond/src/backend/telemetry"
)

const managerID, hrID = "u_4d7e1f60a2b8", "u_9f6e2b41c8d0"

func TestTeamTrend(t *testing.T) {
	t.Parallel()
	pool := migratedDB(t)
	if err := db.SeedTestUsers(context.Background(), pool); err != nil {
		t.Fatal(err)
	}
	people := []string{"u_8f3a2b1c9d0e", "u_2c5b7a90d1e3", "u_3e8d4f12b6a7", "u_5a1c9e83f0d4", "u_6b2f0d74e9c1"}
	for i, id := range people {
		save(t, pool, id, telemetry.Day{Date: day("2026-10-22"), SessionLengthsMin: []int{50, 10 * (i + 1)}, BreakLengthsMin: []int{10}},
			usable("2026-10-22T06:00:00Z", 5*(i+1), 50)...)
		if i < 4 {
			save(t, pool, id, telemetry.Day{Date: day("2026-10-23")}, usable("2026-10-23T06:00:00Z", 5, 50)...)
		}
	}
	// the manager's own day is not part of the team
	save(t, pool, managerID, telemetry.Day{Date: day("2026-10-23")}, usable("2026-10-23T06:00:00Z", 5, 50)...)

	g := New(testConfig, pool, telemetry.New(pool), nil)
	get := func(id, role string) (int, string) {
		token, err := g.newToken(id, role, time.Now())
		if err != nil {
			t.Fatal(err)
		}
		w := send(g.Handler(), "GET", "/api/v1/team/trend?to=2026-10-23&days=7", "", "Authorization", "Bearer "+token)
		return w.Code, w.Body.String()
	}

	code, body := get(managerID, "manager")
	var got struct {
		Name    string
		Members int
		Days    []telemetry.GroupDay
	}
	if err := json.Unmarshal([]byte(body), &got); err != nil || code != 200 || len(got.Days) != 2 {
		t.Fatalf("%d %s", code, body)
	}
	if d := got.Days[0]; got.Name != "Test team" || got.Members != 6 || *d.People != 5 || *d.ActiveMin != 60 ||
		*d.LongestMin != 50 || *d.Breaks != 1 || *d.AfterHoursMin != 0 {
		t.Errorf("5 people: %s", body)
	}
	// FR-22: four people, no numbers
	if !strings.Contains(body, `{"date":"2026-10-23","enough":false,"people":null,"active_min":null,"longest_min":null,"breaks":null,"after_hours_min":null}`) {
		t.Errorf("4 people: %s", body)
	}
	if strings.Contains(body, "u_") || strings.Contains(body, "@") {
		t.Errorf("a person in the answer: %s", body)
	}
	if code, body := get(hrID, "hr_admin"); code != 200 || !strings.Contains(body, `"name":"All teams"`) {
		t.Errorf("hr: %d %s", code, body)
	}
	if code, body := get(exampleID, "employee"); code != 403 || body != `{"error":"forbidden"}` {
		t.Errorf("employee: %d %s", code, body)
	}
}

func TestDeleteData(t *testing.T) {
	t.Parallel()
	pool := migratedDB(t)
	for _, id := range []string{exampleID, otherID} {
		save(t, pool, id, telemetry.Day{Date: day("2026-10-23")}, usable("2026-10-23T06:00:00Z", 3, 50)...)
	}
	g := New(testConfig, pool, telemetry.New(pool), nil)
	token, err := g.newToken(exampleID, "employee", time.Now())
	if err != nil {
		t.Fatal(err)
	}
	want(t, "no token", send(g.Handler(), "DELETE", "/api/v1/me/data", ""), 401, `{"error":"unauthorized"}`)
	want(t, "delete", send(g.Handler(), "DELETE", "/api/v1/me/data", "", "Authorization", "Bearer "+token), 204, "")
	var mine, others int
	if err := pool.QueryRow(context.Background(), `SELECT count(*) FILTER (WHERE pseudo_user_id = $1),
		count(*) FILTER (WHERE pseudo_user_id <> $1) FROM telemetry.windows`, exampleID).Scan(&mine, &others); err != nil {
		t.Fatal(err)
	}
	if mine != 0 || others != 3 {
		t.Errorf("left: %d mine, %d of others", mine, others)
	}
}
