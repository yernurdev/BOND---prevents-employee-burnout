package gateway

import (
	"bytes"
	"context"
	"log/slog"
	"net/http"
	"net/http/httptest"
	"os"
	"strings"
	"testing"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/jackc/pgx/v5/pgxpool"

	"github.com/yernurdev/bond/src/backend/config"
)

var testConfig = config.Config{
	JWTSecret:   strings.Repeat("s", 32),
	AccessTTL:   15 * time.Minute,
	RefreshTTL:  7 * 24 * time.Hour,
	CORSOrigins: []string{"http://localhost:5173"},
}

func newHandler(t *testing.T, url string) http.Handler {
	t.Helper()
	pool, err := pgxpool.New(context.Background(), url) // connects on the first query
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(pool.Close)
	return New(testConfig, pool, nil, nil).Handler()
}

func check(t *testing.T, h http.Handler, method, path string, status int, body string) {
	t.Helper()
	w := httptest.NewRecorder()
	h.ServeHTTP(w, httptest.NewRequest(method, path, nil))
	if w.Code != status || w.Body.String() != body {
		t.Errorf("%s %s: got %d %s, want %d %s", method, path, w.Code, w.Body, status, body)
	}
}

const noDB = "postgres://x:x@127.0.0.1:1/x"

func TestErrorsAreJSON(t *testing.T) {
	h := newHandler(t, noDB)
	check(t, h, "GET", "/nope", 404, `{"error":"not_found"}`)
	check(t, h, "POST", "/healthz", 405, `{"error":"method_not_allowed"}`)
	check(t, h, "GET", "/healthz", 503, `{"error":"database_unavailable"}`)
}

func TestHealthy(t *testing.T) {
	url := os.Getenv("TEST_DATABASE_URL")
	if url == "" {
		t.Skip("TEST_DATABASE_URL is not set, see src/backend/README.md")
	}
	check(t, newHandler(t, url), "GET", "/healthz", 200, `{"status":"ok"}`)
}

func TestPanicAndLogPrivacy(t *testing.T) {
	var out bytes.Buffer
	old := slog.Default()
	slog.SetDefault(slog.New(slog.NewTextHandler(&out, nil)))
	t.Cleanup(func() { slog.SetDefault(old) })

	h := newHandler(t, noDB)
	h.(*gin.Engine).GET("/users/:id", func(*gin.Context) { panic("boom") })
	check(t, h, "GET", "/users/secret-id?email=a@b.c", 500, `{"error":"internal"}`)

	log := out.String()
	if !strings.Contains(log, "boom") || !strings.Contains(log, "route=/users/:id") || !strings.Contains(log, "status=500") {
		t.Errorf("panic or request is not logged: %s", log)
	}
	if strings.Contains(log, "secret-id") || strings.Contains(log, "a@b.c") {
		t.Errorf("the log has data from the URL: %s", log)
	}
}
