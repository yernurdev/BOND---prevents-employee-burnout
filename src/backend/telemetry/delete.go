package telemetry

import "context"

// DeleteUser removes everything about one person (FR-33). Windows go together with their batch.
func (s *Service) DeleteUser(ctx context.Context, userID string) error {
	_, err := s.pool.Exec(ctx, `DELETE FROM telemetry.batches WHERE pseudo_user_id = $1`, userID)
	return err
}
