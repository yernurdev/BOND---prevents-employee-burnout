package config

import (
	"log/slog"
	"reflect"
	"strings"
	"testing"
	"time"
)

var names = []string{"GATEWAY_PORT", "LOG_LEVEL", "SEED_TEST_USERS", "JWT_SECRET", "JWT_ACCESS_TTL_MINUTES", "JWT_REFRESH_TTL_DAYS", "CORS_ALLOWED_ORIGINS"}

// load clears all settings, sets the given ones and calls Load.
func load(t *testing.T, env map[string]string) (Config, error) {
	for _, n := range names {
		t.Setenv(n, env[n])
	}
	return Load()
}

func TestLoad(t *testing.T) {
	got, err := load(t, nil)
	want := Config{Port: 8080, LogLevel: slog.LevelInfo, AccessTTL: 15 * time.Minute, RefreshTTL: 7 * 24 * time.Hour, CORSOrigins: []string{"http://localhost:5173"}}
	if err != nil || !reflect.DeepEqual(got, want) {
		t.Errorf("defaults: %+v, %v", got, err)
	}

	secret := strings.Repeat("s", 32)
	got, err = load(t, map[string]string{"GATEWAY_PORT": "9000", "LOG_LEVEL": "debug", "SEED_TEST_USERS": "true",
		"JWT_SECRET": secret, "JWT_ACCESS_TTL_MINUTES": "5", "JWT_REFRESH_TTL_DAYS": "1", "CORS_ALLOWED_ORIGINS": "https://a.test, https://b.test"})
	want = Config{Port: 9000, LogLevel: slog.LevelDebug, SeedTestUsers: true,
		JWTSecret: secret, AccessTTL: 5 * time.Minute, RefreshTTL: 24 * time.Hour, CORSOrigins: []string{"https://a.test", "https://b.test"}}
	if err != nil || !reflect.DeepEqual(got, want) {
		t.Errorf("values: %+v, %v", got, err)
	}

	for _, bad := range [][2]string{
		{"GATEWAY_PORT", "abc"}, {"GATEWAY_PORT", "70000"}, {"LOG_LEVEL", "loud"}, {"SEED_TEST_USERS", "maybe"},
		{"JWT_SECRET", "short"}, {"JWT_ACCESS_TTL_MINUTES", "0"}, {"JWT_ACCESS_TTL_MINUTES", "16"}, {"JWT_ACCESS_TTL_MINUTES", "x"},
		{"JWT_REFRESH_TTL_DAYS", "0"}, {"JWT_REFRESH_TTL_DAYS", "8"},
	} {
		if _, err := load(t, map[string]string{bad[0]: bad[1]}); err == nil || !strings.Contains(err.Error(), bad[0]) {
			t.Errorf("%v: want an error with the name of the setting, got %v", bad, err)
		}
	}
}
