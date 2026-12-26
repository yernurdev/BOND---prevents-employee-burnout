// Package config reads the backend settings from the environment (config/.env.example).
// The database settings are not here: pgx reads PGHOST, PGUSER, PGPASSWORD etc. itself.
package config

import (
	"fmt"
	"log/slog"
	"os"
	"strconv"
	"strings"
	"time"
)

type Config struct {
	Port          int
	LogLevel      slog.Level
	SeedTestUsers bool
	JWTSecret     string // empty: main creates a random one
	AccessTTL     time.Duration
	RefreshTTL    time.Duration
	CORSOrigins   []string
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
	// HS256 needs a key of at least 32 bytes (RFC 7518, section 3.2).
	if c.JWTSecret = os.Getenv("JWT_SECRET"); c.JWTSecret != "" && len(c.JWTSecret) < 32 {
		return c, fmt.Errorf("JWT_SECRET must be empty or have at least 32 characters")
	}
	minutes, err := strconv.Atoi(env("JWT_ACCESS_TTL_MINUTES", "15"))
	if err != nil || minutes < 1 || minutes > 15 {
		return c, fmt.Errorf("JWT_ACCESS_TTL_MINUTES must be from 1 to 15 (NFR-12)")
	}
	c.AccessTTL = time.Duration(minutes) * time.Minute
	days, err := strconv.Atoi(env("JWT_REFRESH_TTL_DAYS", "7"))
	if err != nil || days < 1 || days > 7 {
		return c, fmt.Errorf("JWT_REFRESH_TTL_DAYS must be from 1 to 7 (NFR-12)")
	}
	c.RefreshTTL = time.Duration(days) * 24 * time.Hour
	for _, o := range strings.Split(env("CORS_ALLOWED_ORIGINS", "http://localhost:5173"), ",") {
		c.CORSOrigins = append(c.CORSOrigins, strings.TrimSpace(o))
	}
	return c, nil
}

func env(name, fallback string) string {
	if v := os.Getenv(name); v != "" {
		return v
	}
	return fallback
}
