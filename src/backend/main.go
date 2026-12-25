// Command backend is the single Go service of the MVP (docs/adr/ADR-004-one-go-service.md).
package main

import (
	"context"
	"crypto/rand"
	"errors"
	"fmt"
	"log/slog"
	"net/http"
	"os"
	"os/signal"
	"syscall"
	"time"

	"github.com/jackc/pgx/v5/pgxpool"

	"github.com/yernurdev/bond/src/backend/config"
	"github.com/yernurdev/bond/src/backend/db"
	"github.com/yernurdev/bond/src/backend/gateway"
	"github.com/yernurdev/bond/src/backend/tasks"
	"github.com/yernurdev/bond/src/backend/telemetry"
)

func main() {
	if err := run(); err != nil {
		slog.Error("backend stopped", "err", err)
		os.Exit(1)
	}
}

func run() error {
	cfg, err := config.Load()
	if err != nil {
		return fmt.Errorf("config: %w", err)
	}
	slog.SetDefault(slog.New(slog.NewJSONHandler(os.Stdout, &slog.HandlerOptions{Level: cfg.LogLevel})))

	if cfg.JWTSecret == "" {
		slog.Warn("JWT_SECRET is empty: using a random one, a restart signs everybody out")
		cfg.JWTSecret = rand.Text() + rand.Text()
	}

	// docker compose stop sends SIGTERM.
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()

	// With an empty string pgx reads PGHOST, PGUSER, PGPASSWORD etc. from the environment.
	pool, err := pgxpool.New(ctx, "")
	if err != nil {
		return fmt.Errorf("db config: %w", err)
	}
	defer pool.Close()
	if err := prepareDB(ctx, pool, cfg.SeedTestUsers); err != nil {
		return err
	}

	gw := gateway.New(cfg, pool, telemetry.New(pool), tasks.New(pool))
	return serve(ctx, &http.Server{
		Addr:              fmt.Sprintf(":%d", cfg.Port),
		Handler:           gw.Handler(),
		ReadHeaderTimeout: 5 * time.Second,
		ReadTimeout:       15 * time.Second,
		WriteTimeout:      30 * time.Second,
		IdleTimeout:       time.Minute,
	})
}

func prepareDB(ctx context.Context, pool *pgxpool.Pool, seed bool) error {
	ctx, cancel := context.WithTimeout(ctx, 30*time.Second)
	defer cancel()
	applied, err := db.Migrate(ctx, pool)
	if err != nil {
		return fmt.Errorf("migrate: %w", err)
	}
	slog.Info("database is ready", "migrations_applied", applied)
	if !seed {
		return nil
	}
	if err := db.SeedTestUsers(ctx, pool); err != nil {
		return fmt.Errorf("seed test users: %w", err)
	}
	slog.Warn("test users with a public password are enabled")
	return nil
}

// serve runs until ctx is cancelled, then lets the current requests finish.
func serve(ctx context.Context, srv *http.Server) error {
	failed := make(chan error, 1)
	go func() { failed <- srv.ListenAndServe() }()
	slog.Info("listening", "addr", srv.Addr)

	select {
	case err := <-failed:
		return err
	case <-ctx.Done():
	}
	slog.Info("stopping")
	ctx, cancel := context.WithTimeout(context.Background(), 8*time.Second) // Docker kills after 10
	defer cancel()
	if err := srv.Shutdown(ctx); err != nil && !errors.Is(err, http.ErrServerClosed) {
		return fmt.Errorf("shutdown: %w", err)
	}
	return nil
}
