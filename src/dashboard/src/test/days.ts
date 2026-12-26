import type { Day, DayWindow, Signals } from '../data/api';
import { addDays, toDay } from '../data/format';

export const TODAY = toDay(new Date());

const SIGNALS: Signals = {
  keys_per_min: 60,
  dwell_ms: 95,
  flight_ms: 200,
  correction_rate: 0.08,
  mouse_speed_px_s: 1412,
  mouse_direction_changes: 37,
  window_switches: null,
};

export function makeDay(
  daysAgo: number,
  signals: Partial<Signals> = {},
  more: Partial<Day> = {},
): Day {
  return {
    date: addDays(TODAY, -daysAgo),
    active_min: 80,
    session_lengths_min: [50, 30],
    break_lengths_min: [10],
    enough_data: true,
    signals: { ...SIGNALS, ...signals },
    ...more,
  };
}

/** Six even days and today. */
export function makeDays(today: Partial<Signals> = {}): Day[] {
  return [...[6, 5, 4, 3, 2, 1].map((n) => makeDay(n)), makeDay(0, today)];
}

export function makeWindow(time: string, keys = 60): DayWindow {
  return {
    ...SIGNALS,
    keys_per_min: keys,
    start: new Date(`${TODAY}T${time}`).toISOString(),
    active_seconds: 200,
    insufficient: false,
  };
}
