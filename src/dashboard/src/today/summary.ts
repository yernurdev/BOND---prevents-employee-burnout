import { useQuery } from '@tanstack/react-query';
import { authorizedRequest } from '../auth/session';

export interface Signals {
  keys_per_min: number | null;
  dwell_ms: number | null;
  flight_ms: number | null;
  correction_rate: number | null;
  mouse_speed_px_s: number | null;
  mouse_direction_changes: number | null;
  window_switches: number | null;
}

/** GET /me/summary, described in src/backend/README.md. */
export interface Summary {
  date: string | null;
  updated_at: string | null;
  active_min: number;
  session_lengths_min: number[];
  break_lengths_min: number[];
  after_hours_min: number;
  category_min: Record<string, number> | null;
  enough_data: boolean;
  signals: Signals;
  calibration: { days: number; days_needed: number };
}

export type DayState = 'empty' | 'insufficient' | 'calibrating' | 'ready';

/** What the screen says first. Without the baseline there is no level, so none is shown (FR-11). */
export function dayState(summary: Summary): DayState {
  if (!summary.updated_at) return 'empty';
  if (!summary.enough_data) return 'insufficient'; // FR-10
  if (summary.calibration.days < summary.calibration.days_needed) return 'calibrating';
  return 'ready';
}

/** The agent sends a batch every 5 minutes. Asking once a minute shows it in time (NFR-08). */
export function useSummary(date: string) {
  return useQuery({
    queryKey: ['summary', date],
    queryFn: () => authorizedRequest<Summary>(`/me/summary?date=${date}`),
    refetchInterval: 60_000,
  });
}
