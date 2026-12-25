// Package db holds the database migrations and the test accounts.
package db

import (
	"context"
	"embed"
	"fmt"
	"io/fs"

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgxpool"
	"github.com/jackc/pgx/v5/stdlib"
	"github.com/pressly/goose/v3"
	"github.com/pressly/goose/v3/lock"
	"golang.org/x/crypto/bcrypt"
)

//go:embed migrations/*.sql
var migrations embed.FS

// TestPassword is the password of every test account. It is public: never seed a server with real data.
const TestPassword = "bond-test"

func newProvider(pool *pgxpool.Pool) (*goose.Provider, error) {
	files, err := fs.Sub(migrations, "migrations")
	if err != nil {
		return nil, err
	}
	// The lock keeps two backends that start together from migrating at the same time.
	locker, err := lock.NewPostgresSessionLocker()
	if err != nil {
		return nil, err
	}
	return goose.NewProvider(goose.DialectPostgres, stdlib.OpenDBFromPool(pool), files,
		goose.WithSessionLocker(locker))
}

// Migrate applies the migrations that the database does not have yet and returns how many it applied.
func Migrate(ctx context.Context, pool *pgxpool.Pool) (int, error) {
	p, err := newProvider(pool)
	if err != nil {
		return 0, err
	}
	results, err := p.Up(ctx)
	return len(results), err
}

// SeedTestUsers adds a test team with an employee and a manager. Existing accounts are not changed.
func SeedTestUsers(ctx context.Context, pool *pgxpool.Pool) error {
	hash, err := bcrypt.GenerateFromPassword([]byte(TestPassword), bcrypt.DefaultCost)
	if err != nil {
		return err
	}
	return pgx.BeginFunc(ctx, pool, func(tx pgx.Tx) error {
		if _, err := tx.Exec(ctx, `INSERT INTO gateway.teams (name, department)
			VALUES ('Test team', 'Test department') ON CONFLICT DO NOTHING`); err != nil {
			return fmt.Errorf("team: %w", err)
		}
		// The employee has the pseudo_user_id of schemas/examples/batch, so the examples can be sent as is.
		for _, u := range []struct{ email, role, pseudoID string }{
			{"employee@bond.test", "employee", "u_8f3a2b1c9d0e"},
			{"manager@bond.test", "manager", "u_4d7e1f60a2b8"},
		} {
			if _, err := tx.Exec(ctx, `INSERT INTO gateway.users (email, password_hash, role, pseudo_user_id, team_id)
				SELECT $1, $2, $3, $4, id FROM gateway.teams WHERE name = 'Test team'
				ON CONFLICT DO NOTHING`, u.email, string(hash), u.role, u.pseudoID); err != nil {
				return fmt.Errorf("%s: %w", u.email, err)
			}
		}
		return nil
	})
}
