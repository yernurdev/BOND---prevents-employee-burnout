// Package telemetry stores the batches and computes baselines, Z-scores and summaries.
// It uses only the "telemetry" database schema and knows people only by pseudo_user_id (NFR-04).
package telemetry

import "github.com/jackc/pgx/v5/pgxpool"

type Service struct {
	pool *pgxpool.Pool
}

func New(pool *pgxpool.Pool) *Service {
	return &Service{pool: pool}
}
