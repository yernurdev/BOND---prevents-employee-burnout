// Package tasks suggests a task order from the mock tracker and the user's focus hours.
// It uses only the "tasks" database schema.
package tasks

import "github.com/jackc/pgx/v5/pgxpool"

type Service struct {
	pool *pgxpool.Pool
}

func New(pool *pgxpool.Pool) *Service {
	return &Service{pool: pool}
}
