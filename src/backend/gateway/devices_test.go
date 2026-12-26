package gateway

import (
	"context"
	"encoding/json"
	"net/http"
	"strings"
	"testing"
	"time"

	"github.com/yernurdev/bond/src/backend/db"
	"github.com/yernurdev/bond/src/backend/telemetry"
)

func TestConnectComputer(t *testing.T) {
	t.Parallel()
	ctx := context.Background()
	pool := migratedDB(t)
	if err := db.SeedTestUsers(ctx, pool); err != nil {
		t.Fatal(err)
	}
	g := New(testConfig, pool, telemetry.New(pool), nil)
	h := g.Handler()
	person, err := g.newToken(exampleID, "employee", time.Now())
	if err != nil {
		t.Fatal(err)
	}
	post := func(name, path, body, token string, code int) map[string]any {
		t.Helper()
		w := send(h, "POST", "/api/v1"+path, body, "Authorization", "Bearer "+token)
		if w.Code != code {
			t.Fatalf("%s: %d %s, want %d", name, w.Code, w.Body, code)
		}
		var out map[string]any
		if err := json.Unmarshal(w.Body.Bytes(), &out); err != nil {
			t.Fatal(err)
		}
		return out
	}
	exec := func(query string) {
		t.Helper()
		if _, err := pool.Exec(ctx, query); err != nil {
			t.Fatal(err)
		}
	}
	link := func() (secret, code string) {
		t.Helper()
		out := post("link", "/devices/link", `{"os":"macos","consent_version":4}`, "", 200)
		url := out["url"].(string)
		_, code, found := strings.Cut(url, testConfig.CORSOrigins[0]+"/connect?code=")
		if !found {
			t.Fatalf("url: %s", url)
		}
		return `{"secret":"` + out["secret"].(string) + `"}`, code
	}
	agree := func(code string, version string) string {
		return `{"code":"` + code + `","consent_version":` + version + `}`
	}

	post("wrong system", "/devices/link", `{"os":"linux","consent_version":4}`, "", 400)
	secret, code := link()
	post("nobody agreed yet", "/devices/pair", secret, "", 202)
	post("agree without sign-in", "/devices/approve", agree(code, "4"), "", 401)
	post("agree to another text", "/devices/approve", agree(code, "3"), person, 409)
	post("unknown code", "/devices/approve", agree("x", "4"), person, 404)

	exec(`UPDATE gateway.users SET collection_stopped = true`)
	post("agree", "/devices/approve", agree(code, "4"), person, 200)
	want(t, "collecting is on again", send(h, "GET", "/api/v1/me/collection", "", "Authorization", "Bearer "+person),
		200, `{"stopped":false,"agent_online":false,"agent_collecting":false}`)
	post("agree twice", "/devices/approve", agree(code, "4"), person, 404)
	device := post("pair", "/devices/pair", secret, "", 200)["device_token"].(string)
	post("pair twice", "/devices/pair", secret, "", 404)

	body := `{"device_token":"` + device + `"}`
	agent := post("token", "/devices/token", body, "", 200)["access_token"].(string)
	want(t, "agent me", send(h, "GET", "/api/v1/me", "", "Authorization", "Bearer "+agent),
		200, `{"email":"employee@bond.test","role":"employee","user_id":"`+exampleID+`"}`)
	post("agent check-in", "/me/agent", `{"collecting":true}`, agent, 200)
	post("agent batch", "/batches", read(t, schemas+"examples/batch/valid/01-typical-one-window.json"), agent, 202)
	for _, r := range []string{"GET /me/summary", "GET /me/trend", "GET /me/windows", "GET /me/collection",
		"PUT /me/collection", "DELETE /me/data", "POST /devices/approve", "GET /team/trend"} {
		method, path, _ := strings.Cut(r, " ")
		want(t, "agent "+r, send(h, method, "/api/v1"+path, "", "Authorization", "Bearer "+agent),
			http.StatusForbidden, `{"error":"forbidden"}`)
	}

	post("wrong device token", "/devices/token", `{"device_token":"x"}`, "", 401)
	exec(`UPDATE gateway.devices SET revoked_at = now()`)
	post("revoked", "/devices/token", body, "", 401)

	secret, code = link()
	exec(`UPDATE gateway.device_links SET expires_at = now()`)
	post("agree too late", "/devices/approve", agree(code, "4"), person, 404)
	post("pair too late", "/devices/pair", secret, "", 404)

	exec(`INSERT INTO gateway.device_links (secret_hash, code, os, consent_version, expires_at)
		SELECT sha256(n::text::bytea), n, 'macos', 4, now() + interval '1 hour'
		FROM generate_series(1, 1000) n`)
	post("too many links", "/devices/link", `{"os":"windows","consent_version":4}`, "", 429)
}
