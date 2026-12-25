package config

import (
	"log/slog"
	"testing"
)

func set(t *testing.T, port, level, seed string) {
	t.Setenv("GATEWAY_PORT", port)
	t.Setenv("LOG_LEVEL", level)
	t.Setenv("SEED_TEST_USERS", seed)
}

func TestLoad(t *testing.T) {
	set(t, "", "", "")
	if c, err := Load(); err != nil || c != (Config{Port: 8080, LogLevel: slog.LevelInfo}) {
		t.Errorf("defaults: %+v, %v", c, err)
	}
	set(t, "9000", "debug", "true")
	if c, err := Load(); err != nil || c != (Config{Port: 9000, LogLevel: slog.LevelDebug, SeedTestUsers: true}) {
		t.Errorf("values: %+v, %v", c, err)
	}
	for _, bad := range [][3]string{{"abc", "", ""}, {"70000", "", ""}, {"", "loud", ""}, {"", "", "maybe"}} {
		set(t, bad[0], bad[1], bad[2])
		if _, err := Load(); err == nil {
			t.Errorf("%v: want an error", bad)
		}
	}
}
