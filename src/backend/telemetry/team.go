package telemetry

import (
	"context"

	"github.com/jackc/pgx/v5"
)

// MinGroup is the smallest group that can be shown (FR-22).
const MinGroup = 5

// GroupDay has averages per person. Without Enough there are no numbers at all.
type GroupDay struct {
	Date          Date     `json:"date"`
	Enough        bool     `json:"enough"`
	People        *int     `json:"people"`
	ActiveMin     *int     `json:"active_min"`
	LongestMin    *int     `json:"longest_min"`
	Breaks        *float64 `json:"breaks"`
	AfterHoursMin *int     `json:"after_hours_min"`
}

// GroupTrend returns the days on which somebody of the group was active, oldest first.
func (s *Service) GroupTrend(ctx context.Context, userIDs []string, to Date, days int) ([]GroupDay, error) {
	rows, err := s.pool.Query(ctx, `
		WITH b AS (
			SELECT * FROM telemetry.batches
			WHERE pseudo_user_id = ANY($1) AND day_date > $2::date - $3::int AND day_date <= $2::date
		), last AS (
			SELECT DISTINCT ON (b.pseudo_user_id, day_date) b.*
			FROM b LEFT JOIN telemetry.windows w USING (batch_id)
			ORDER BY b.pseudo_user_id, day_date, w.window_start DESC NULLS LAST, received_at DESC
		), active AS (
			SELECT b.pseudo_user_id, day_date, sum(active_seconds) / 60.0 AS minutes
			FROM b JOIN telemetry.windows w USING (batch_id) GROUP BY 1, 2
		), people AS (
			SELECT day_date, minutes, after_hours_min,
				coalesce((SELECT max(m) FROM unnest(session_lengths_min) m), 0) AS longest,
				cardinality(break_lengths_min) AS breaks
			FROM last JOIN active USING (pseudo_user_id, day_date) WHERE minutes > 0
		), grouped AS (
			SELECT day_date, count(*)::int AS n, round(avg(minutes))::int AS minutes, round(avg(longest))::int AS longest,
				round(avg(breaks), 1)::float8 AS breaks, round(avg(after_hours_min))::int AS after_hours
			FROM people GROUP BY 1
		)
		SELECT day_date, n >= $4,
			CASE WHEN n >= $4 THEN n END, CASE WHEN n >= $4 THEN minutes END, CASE WHEN n >= $4 THEN longest END,
			CASE WHEN n >= $4 THEN breaks END, CASE WHEN n >= $4 THEN after_hours END
		FROM grouped ORDER BY 1`, userIDs, to.Time, days, MinGroup)
	if err != nil {
		return nil, err
	}
	return pgx.AppendRows([]GroupDay{}, rows, func(row pgx.CollectableRow) (d GroupDay, err error) {
		err = row.Scan(&d.Date.Time, &d.Enough, &d.People, &d.ActiveMin, &d.LongestMin, &d.Breaks, &d.AfterHoursMin)
		return d, err
	})
}
