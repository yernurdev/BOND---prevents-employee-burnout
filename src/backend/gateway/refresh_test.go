package gateway

import (
	"context"
	"encoding/json"
	"net/http"
	"strings"
	"testing"

	"github.com/yernurdev/bond/src/backend/db"
	"github.com/yernurdev/bond/src/backend/telemetry"
)

func TestRefresh(t *testing.T) {
	t.Parallel()
	pool := migratedDB(t)
	if err := db.SeedTestUsers(context.Background(), pool); err != nil {
		t.Fatal(err)
	}
	h := New(testConfig, pool, telemetry.New(pool), nil).Handler()
	body := `{"email":"employee@bond.test","password":"bond-test"`

	// the agent does not ask for it
	if w := send(h, "POST", "/api/v1/auth/login", body+`}`); len(w.Result().Cookies()) != 0 {
		t.Error("cookie without remember")
	}
	cookies := send(h, "POST", "/api/v1/auth/login", body+`,"remember":true}`).Result().Cookies()
	if len(cookies) != 1 || !cookies[0].HttpOnly || cookies[0].SameSite != http.SameSiteStrictMode ||
		cookies[0].Path != "/api/v1/auth" || cookies[0].MaxAge != 7*24*3600 {
		t.Fatalf("cookies: %v", cookies)
	}
	cookie := cookies[0].Name + "=" + cookies[0].Value

	w := send(h, "POST", "/api/v1/auth/refresh", "", "Cookie", cookie)
	var out struct {
		Token string `json:"access_token"`
	}
	if err := json.Unmarshal(w.Body.Bytes(), &out); err != nil || w.Code != 200 {
		t.Fatalf("refresh: %d %s", w.Code, w.Body)
	}
	if w := send(h, "GET", "/api/v1/me", "", "Authorization", "Bearer "+out.Token); !strings.Contains(w.Body.String(), "employee@bond.test") {
		t.Errorf("me: %s", w.Body)
	}

	const no = `{"error":"unauthorized"}`
	want(t, "no cookie", send(h, "POST", "/api/v1/auth/refresh", ""), 401, no)
	want(t, "wrong cookie", send(h, "POST", "/api/v1/auth/refresh", "", "Cookie", "bond_refresh=x"), 401, no)
	want(t, "logout", send(h, "POST", "/api/v1/auth/logout", "", "Cookie", cookie), 204, "")
	want(t, "after logout", send(h, "POST", "/api/v1/auth/refresh", "", "Cookie", cookie), 401, no)

	c := send(h, "POST", "/api/v1/auth/login", body+`,"remember":true}`).Result().Cookies()[0]
	if _, err := pool.Exec(context.Background(), `UPDATE gateway.refresh_tokens SET expires_at = now()`); err != nil {
		t.Fatal(err)
	}
	want(t, "expired", send(h, "POST", "/api/v1/auth/refresh", "", "Cookie", c.Name+"="+c.Value), 401, no)
}
