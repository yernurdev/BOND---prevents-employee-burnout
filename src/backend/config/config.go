// Package config reads the backend settings from the environment (config/.env.example).
// The database settings are not here: pgx reads PGHOST, PGUSER, PGPASSWORD etc. itself.
package config

import (
	"fmt"
	"log/slog"
	"os"
	"strconv"
)

type Config struct {
	Port          int
	LogLevel      slog.Level
	SeedTestUsers bool
}

// Load returns an error for a wrong value, so a typo stops the start instead of being ignored.
func Load() (Config, error) {
	var c Config
	var err error
	if c.Port, err = strconv.Atoi(env("GATEWAY_PORT", "8080")); err != nil || c.Port < 1 || c.Port > 65535 {
		return c, fmt.Errorf("GATEWAY_PORT must be a port number")
	}
	if err = c.LogLevel.UnmarshalText([]byte(env("LOG_LEVEL", "info"))); err != nil {
		return c, fmt.Errorf("LOG_LEVEL must be debug, info, warn or error")
	}
	if c.SeedTestUsers, err = strconv.ParseBool(env("SEED_TEST_USERS", "false")); err != nil {
		return c, fmt.Errorf("SEED_TEST_USERS must be true or false")
	}
	return c, nil
}

func env(name, fallback string) string {
	if v := os.Getenv(name); v != "" {
		return v
	}
	return fallback
}
