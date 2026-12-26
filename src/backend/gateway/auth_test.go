package gateway

import (
	"context"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/golang-jwt/jwt/v5"

	"github.com/yernurdev/bond/src/backend/db"
	"github.com/yernurdev/bond/src/backend/db/dbtest"
)

func send(h http.Handler, method, path, body string, headers ...string) *httptest.ResponseRecorder {
	r := httptest.NewRequest(method, path, strings.NewReader(body))
	for i := 0; i < len(headers); i += 2 {
		r.Header.Set(headers[i], headers[i+1])
	}
	w := httptest.NewRecorder()
	h.ServeHTTP(w, r)
	return w
}

func want(t *testing.T, name string, w *httptest.ResponseRecorder, status int, body string) {
	t.Helper()
	if w.Code != status || w.Body.String() != body {
		t.Errorf("%s: got %d %s, want %d %s", name, w.Code, w.Body, status, body)
	}
}

func TestLogin(t *testing.T) {
	ctx := context.Background()
	pool := dbtest.New(t)
	if _, err := db.Migrate(ctx, pool); err != nil {
		t.Fatal(err)
	}
	if err := db.SeedTestUsers(ctx, pool); err != nil {
		t.Fatal(err)
	}
	h := New(testConfig, pool, nil, nil).Handler()

	for _, u := range []struct{ login, email, role, id string }{
		{"employee@bond.test", "employee@bond.test", "employee", "u_8f3a2b1c9d0e"},
		{"Manager@BOND.test", "manager@bond.test", "manager", "u_4d7e1f60a2b8"},
	} {
		w := send(h, "POST", "/api/v1/auth/login", `{"email":"`+u.login+`","password":"`+db.TestPassword+`"}`)
		var out struct {
			Token     string `json:"access_token"`
			Type      string `json:"token_type"`
			ExpiresIn int    `json:"expires_in"`
		}
		if err := json.Unmarshal(w.Body.Bytes(), &out); err != nil || w.Code != 200 || out.Type != "Bearer" || out.ExpiresIn != 900 {
			t.Fatalf("%s: %d %s", u.login, w.Code, w.Body)
		}
		// The token itself must live 15 minutes, not only the number in the answer.
		var cl claims
		if _, _, err := jwt.NewParser().ParseUnverified(out.Token, &cl); err != nil {
			t.Fatal(err)
		}
		if cl.Subject != u.id || cl.Role != u.role || cl.ExpiresAt.Sub(cl.IssuedAt.Time) != 15*time.Minute {
			t.Errorf("%s: claims %+v", u.login, cl)
		}
		want(t, u.login, send(h, "GET", "/api/v1/me", "", "Authorization", "Bearer "+out.Token),
			200, `{"email":"`+u.email+`","role":"`+u.role+`","user_id":"`+u.id+`"}`)
	}

	// The answer must not show whether the e-mail exists.
	const wrong = `{"error":"invalid_credentials"}`
	want(t, "wrong password", send(h, "POST", "/api/v1/auth/login", `{"email":"employee@bond.test","password":"x"}`), 401, wrong)
	want(t, "unknown e-mail", send(h, "POST", "/api/v1/auth/login", `{"email":"nobody@bond.test","password":"bond-test"}`), 401, wrong)
	want(t, "password of the dummy hash", send(h, "POST", "/api/v1/auth/login", `{"email":"nobody@bond.test","password":"no such user"}`), 401, wrong)

	token, err := New(testConfig, pool, nil, nil).newToken("u_00000000", "employee", time.Now())
	if err != nil {
		t.Fatal(err)
	}
	want(t, "deleted user", send(h, "GET", "/api/v1/me", "", "Authorization", "Bearer "+token), 401, `{"error":"unauthorized"}`)
}

func TestLoginBadRequest(t *testing.T) {
	h := newHandler(t, noDB)
	for _, body := range []string{``, `[]`, `{}`, `{"email":"employee@bond.test"}`, `{"email":"no","password":"x"}`,
		`{"email":"a@b.test","password":"` + strings.Repeat("x", 5000) + `"}`} {
		want(t, body[:min(len(body), 50)], send(h, "POST", "/api/v1/auth/login", body), 400, `{"error":"invalid_request"}`)
	}
	want(t, "no database", send(h, "POST", "/api/v1/auth/login", `{"email":"a@b.test","password":"x"}`),
		503, `{"error":"database_unavailable"}`)
}

// NFR-12: every endpoint needs a token. It reads the list of routes, so it also checks new ones.
func TestEveryEndpointNeedsToken(t *testing.T) {
	public := map[string]bool{"GET /healthz": true, "POST /api/v1/auth/login": true,
		"POST /api/v1/devices/link": true, "POST /api/v1/devices/pair": true, "POST /api/v1/devices/token": true}
	h := newHandler(t, noDB)
	checked := 0
	for _, r := range h.(*gin.Engine).Routes() {
		if name := r.Method + " " + r.Path; !public[name] {
			want(t, name, send(h, r.Method, r.Path, ""), 401, `{"error":"unauthorized"}`)
			checked++
		}
	}
	if checked == 0 {
		t.Error("no protected endpoints were checked")
	}
}

func TestBadTokens(t *testing.T) {
	h := newHandler(t, noDB)
	sign := func(m jwt.SigningMethod, key any, c jwt.Claims) string {
		s, err := jwt.NewWithClaims(m, c).SignedString(key)
		if err != nil {
			t.Fatal(err)
		}
		return s
	}
	secret := []byte(testConfig.JWTSecret)
	valid := jwt.MapClaims{"sub": "u_8f3a2b1c9d0e", "role": "employee", "exp": time.Now().Add(time.Minute).Unix()}
	good := sign(jwt.SigningMethodHS256, secret, valid)
	expired, err := New(testConfig, nil, nil, nil).newToken("u_8f3a2b1c9d0e", "employee", time.Now().Add(-16*time.Minute))
	if err != nil {
		t.Fatal(err)
	}

	for name, header := range map[string]string{
		"empty":           "Bearer ",
		"not a JWT":       "Bearer device-token",
		"no scheme":       good,
		"other scheme":    "Basic " + good,
		"expired":         "Bearer " + expired,
		"no expiry":       "Bearer " + sign(jwt.SigningMethodHS256, secret, jwt.MapClaims{"sub": "u_8f3a2b1c9d0e"}),
		"other secret":    "Bearer " + sign(jwt.SigningMethodHS256, []byte("another"), valid),
		"other algorithm": "Bearer " + sign(jwt.SigningMethodHS512, secret, valid),
		"not signed":      "Bearer " + sign(jwt.SigningMethodNone, jwt.UnsafeAllowNoneSignatureType, valid),
	} {
		want(t, name, send(h, "GET", "/api/v1/me", "", "Authorization", header), 401, `{"error":"unauthorized"}`)
	}
	// The good token passes the check and stops only at the database, so the cases above fail for their own reason.
	want(t, "good", send(h, "GET", "/api/v1/me", "", "Authorization", "Bearer "+good), 503, `{"error":"database_unavailable"}`)
}

func TestCORS(t *testing.T) {
	h := newHandler(t, noDB)
	for origin, allowed := range map[string]string{"http://localhost:5173": "http://localhost:5173", "http://evil.test": ""} {
		w := send(h, "OPTIONS", "/api/v1/me", "", "Origin", origin, "Access-Control-Request-Method", "GET")
		if got := w.Header().Get("Access-Control-Allow-Origin"); got != allowed || (w.Code == 204) != (allowed != "") {
			t.Errorf("preflight from %s: %d, allowed origin %q", origin, w.Code, got)
		}
		// The page must be able to read an error too.
		w = send(h, "GET", "/api/v1/me", "", "Origin", origin)
		if got := w.Header().Get("Access-Control-Allow-Origin"); got != allowed || w.Code != 401 {
			t.Errorf("request from %s: %d, allowed origin %q", origin, w.Code, got)
		}
	}
}
