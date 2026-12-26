package db

import (
	"context"
	"errors"
	"testing"

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgconn"
	"github.com/jackc/pgx/v5/pgxpool"
	"golang.org/x/crypto/bcrypt"

	"github.com/yernurdev/bond/src/backend/db/dbtest"
)

func migrated(t *testing.T) *pgxpool.Pool {
	t.Helper()
	pool := dbtest.New(t)
	if _, err := Migrate(context.Background(), pool); err != nil {
		t.Fatal(err)
	}
	return pool
}

// wantCode checks that the query fails with the given PostgreSQL error code.
func wantCode(t *testing.T, pool *pgxpool.Pool, code, sql string, args ...any) {
	t.Helper()
	_, err := pool.Exec(context.Background(), sql, args...)
	var pgErr *pgconn.PgError
	if !errors.As(err, &pgErr) || pgErr.Code != code {
		t.Errorf("want error %s, got %v", code, err)
	}
}

func mustExec(t *testing.T, pool *pgxpool.Pool, sql string, args ...any) {
	t.Helper()
	if _, err := pool.Exec(context.Background(), sql, args...); err != nil {
		t.Fatal(err)
	}
}

const (
	uniqueViolation = "23505"
	checkViolation  = "23514"

	insertBatch = `INSERT INTO telemetry.batches
		(batch_id, pseudo_user_id, day_date, session_lengths_min, break_lengths_min, after_hours_min)
		VALUES ($1, 'u_8f3a2b1c9d0e', '2026-10-23', '{50,30}', '{10}', 0)`
	insertWindow = `INSERT INTO telemetry.windows
		(pseudo_user_id, window_start, batch_id, active_seconds, insufficient, outside_working_hours, keys_per_min)
		VALUES ('u_8f3a2b1c9d0e', $1, $2, $3, $4, $5, $6)`
	batchA = "0b7f6c1e-3a52-4c1d-9e0f-6a7b8c9d0e1f"
	batchB = "1c8f6c1e-3a52-4c1d-9e0f-6a7b8c9d0e1f"
)

func TestMigrateCleanDB(t *testing.T) {
	ctx := context.Background()
	pool := dbtest.New(t)
	n, err := Migrate(ctx, pool)
	if err != nil || n == 0 {
		t.Fatalf("first run: applied %d, err %v", n, err)
	}
	if n, err := Migrate(ctx, pool); err != nil || n != 0 {
		t.Fatalf("second run must do nothing: applied %d, err %v", n, err)
	}
	p, err := newProvider(pool)
	if err != nil {
		t.Fatal(err)
	}
	if _, err := p.DownTo(ctx, 0); err != nil {
		t.Fatalf("down: %v", err)
	}
	if _, err := p.Up(ctx); err != nil {
		t.Fatalf("up after down: %v", err)
	}
}

func TestBatchIsSavedOnce(t *testing.T) {
	pool := migrated(t)
	mustExec(t, pool, insertBatch, batchA)
	wantCode(t, pool, uniqueViolation, insertBatch, batchA)

	// A batch has up to 288 windows, so batch_id repeats in telemetry.windows.
	mustExec(t, pool, insertWindow, "2026-10-23T10:05:00Z", batchA, 241, false, false, 58.2)
	mustExec(t, pool, insertWindow, "2026-10-23T10:10:00Z", batchA, 200, false, false, 40)

	// The same window cannot be counted twice, even from another batch.
	mustExec(t, pool, insertBatch, batchB)
	wantCode(t, pool, uniqueViolation, insertWindow, "2026-10-23T10:05:00Z", batchB, 241, false, false, 58.2)
}

func TestWindowRules(t *testing.T) {
	pool := migrated(t)
	mustExec(t, pool, insertBatch, batchA)
	mustExec(t, pool, insertWindow, "2026-10-23T20:00:00Z", batchA, 241, false, true, nil)

	wantCode(t, pool, checkViolation, insertWindow, "2026-10-23T20:05:00Z", batchA, 241, false, true, 58.2) // FR-44
	wantCode(t, pool, checkViolation, insertWindow, "2026-10-23T10:05:00Z", batchA, 10, false, false, 5)    // FR-10
	wantCode(t, pool, checkViolation, insertWindow, "2026-10-23T10:07:00Z", batchA, 241, false, false, 5)   // 5-minute boundary
}

func TestSeedTestUsers(t *testing.T) {
	ctx := context.Background()
	pool := migrated(t)
	for range 2 { // the second run must not fail or add rows
		if err := SeedTestUsers(ctx, pool); err != nil {
			t.Fatal(err)
		}
	}
	rows, err := pool.Query(ctx, `SELECT u.role, u.password_hash FROM gateway.users u
		JOIN gateway.teams t ON t.id = u.team_id ORDER BY u.role`)
	if err != nil {
		t.Fatal(err)
	}
	users, err := pgx.CollectRows(rows, pgx.RowToStructByPos[struct{ Role, Hash string }])
	if err != nil {
		t.Fatal(err)
	}
	if len(users) != 8 || users[5].Role != "employee" || users[6].Role != "hr_admin" || users[7].Role != "manager" {
		t.Fatalf("want 6 employees, HR and a manager, got %+v", users)
	}
	for _, u := range users {
		if err := bcrypt.CompareHashAndPassword([]byte(u.Hash), []byte(TestPassword)); err != nil {
			t.Errorf("%s: %v", u.Role, err)
		}
	}
	wantCode(t, pool, uniqueViolation, `INSERT INTO gateway.users (email, password_hash, role)
		VALUES ('Employee@bond.test', 'x', 'employee')`)
	// Without an explicit value the database creates a valid pseudonymous ID.
	mustExec(t, pool, `INSERT INTO gateway.users (email, password_hash, role) VALUES ('new@bond.test', 'x', 'hr_admin')`)
	wantCode(t, pool, checkViolation, `INSERT INTO gateway.users (email, password_hash, role)
		VALUES ('x@bond.test', 'x', 'root')`)
}
