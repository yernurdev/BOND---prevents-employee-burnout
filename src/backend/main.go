// Command backend is the single Go service of the MVP (docs/adr/ADR-004-one-go-service.md).
package main

import (
	"context"
	"log"
	"net/http"
	"os"
	"time"

	"github.com/jackc/pgx/v5/pgxpool"

	"github.com/yernurdev/bond/src/backend/db"
)

func main() {
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()

	// With an empty string pgx reads PGHOST, PGUSER, PGPASSWORD etc. from the environment.
	pool, err := pgxpool.New(ctx, "")
	if err != nil {
		log.Fatalf("db config: %v", err)
	}
	applied, err := db.Migrate(ctx, pool)
	if err != nil {
		log.Fatalf("migrate: %v", err)
	}
	log.Printf("migrations applied: %d", applied)
	if os.Getenv("SEED_TEST_USERS") == "true" {
		if err := db.SeedTestUsers(ctx, pool); err != nil {
			log.Fatalf("seed test users: %v", err)
		}
		log.Print("test users are enabled")
	}

	http.HandleFunc("GET /healthz", func(w http.ResponseWriter, r *http.Request) {
		ctx, cancel := context.WithTimeout(r.Context(), 2*time.Second)
		defer cancel()
		if err := pool.Ping(ctx); err != nil {
			http.Error(w, "db unavailable", http.StatusServiceUnavailable)
			return
		}
		_, _ = w.Write([]byte("ok"))
	})

	port := os.Getenv("GATEWAY_PORT")
	if port == "" {
		port = "8080"
	}
	log.Printf("listening on :%s", port)
	log.Fatal(http.ListenAndServe(":"+port, nil))
}
