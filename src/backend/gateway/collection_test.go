package gateway

import (
	"context"
	"testing"
	"time"

	"github.com/yernurdev/bond/src/backend/db"
	"github.com/yernurdev/bond/src/backend/telemetry"
)

func TestStopCollecting(t *testing.T) {
	t.Parallel()
	pool := migratedDB(t)
	if err := db.SeedTestUsers(context.Background(), pool); err != nil {
		t.Fatal(err)
	}
	g := New(testConfig, pool, telemetry.New(pool), nil)
	h := g.Handler()
	token, err := g.newToken(exampleID, "employee", time.Now())
	if err != nil {
		t.Fatal(err)
	}
	call := func(name, method, path, body string, code int, answer string) {
		t.Helper()
		want(t, name, send(h, method, "/api/v1"+path, body, "Authorization", "Bearer "+token), code, answer)
	}
	batch := read(t, schemas+"examples/batch/valid/01-typical-one-window.json")

	call("new", "GET", "/me/collection", "", 200, `{"stopped":false,"agent_online":false,"agent_collecting":false}`)
	call("agent starts", "POST", "/me/agent", `{"collecting":true}`, 200, `{"stopped":false,"agent_online":true,"agent_collecting":true}`)
	call("empty body", "PUT", "/me/collection", `{}`, 400, `{"error":"invalid_request"}`)
	call("stop", "PUT", "/me/collection", `{"stopped":true}`, 200, `{"stopped":true,"agent_online":true,"agent_collecting":true}`)
	call("batch after stop", "POST", "/batches", batch, 409, `{"error":"collection_stopped"}`)
	call("agent stops", "POST", "/me/agent", `{"collecting":false}`, 200, `{"stopped":true,"agent_online":true,"agent_collecting":false}`)

	if _, err := pool.Exec(context.Background(), `UPDATE gateway.users SET agent_seen_at = now() - interval '1 minute'`); err != nil {
		t.Fatal(err)
	}
	call("agent is gone", "GET", "/me/collection", "", 200, `{"stopped":true,"agent_online":false,"agent_collecting":false}`)
	call("start again", "PUT", "/me/collection", `{"stopped":false}`, 200, `{"stopped":false,"agent_online":false,"agent_collecting":false}`)
	call("batch after start", "POST", "/batches", batch, 202, `{"status":"saved"}`)
}
