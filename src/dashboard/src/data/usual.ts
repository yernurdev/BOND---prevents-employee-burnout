import type { Day } from './api';
import { addDays } from './format';
import { SIGNALS, type SignalInfo, type SignalKey } from './signals';

export const DAYS_NEEDED = 5; // FR-11
const LOOK_BACK_DAYS = 28;

export interface Range {
  mean: number;
  low: number;
  high: number;
}

export interface Change {
  signal: SignalInfo;
  value: number;
  /** 0.12 = 12 % above usual */
  share: number;
  /** distance from usual, 1 = edge of the usual range */
  distance: number;
}

export function daysBefore(days: Day[], day: string): Day[] {
  const from = addDays(day, -LOOK_BACK_DAYS);
  return days.filter((d) => d.enough_data && d.date < day && d.date >= from);
}

export function rangeOf(values: number[]): Range | null {
  if (values.length < DAYS_NEEDED) return null;
  const mean = values.reduce((sum, v) => sum + v, 0) / values.length;
  const variance = values.reduce((sum, v) => sum + (v - mean) ** 2, 0) / (values.length - 1);
  // very even days would make every tiny change look big
  const spread = Math.max(1.5 * Math.sqrt(variance), 0.05 * Math.abs(mean));
  return { mean, low: Math.max(0, mean - spread), high: mean + spread };
}

export function usualRange(days: Day[], day: string, key: SignalKey): Range | null {
  const values = daysBefore(days, day).map((d) => d.signals[key]);
  return rangeOf(values.filter((v) => v !== null));
}

export function changeOf(days: Day[], day: Day, signal: SignalInfo): Change | null {
  const value = day.signals[signal.key];
  const usual = usualRange(days, day.date, signal.key);
  if (value === null || !usual || usual.mean === 0) return null;
  return {
    signal,
    value,
    share: value / usual.mean - 1,
    distance: Math.abs(value - usual.mean) / (usual.high - usual.mean),
  };
}

/** What is outside the usual range, the biggest change first (FR-30). */
export function biggestChanges(days: Day[], day: Day): Change[] {
  if (!day.enough_data) return [];
  return SIGNALS.map((signal) => changeOf(days, day, signal))
    .filter((change) => change !== null)
    .filter((change) => change.distance > 1)
    .sort((a, b) => b.distance - a.distance);
}

export function percent(share: number): string {
  const value = Math.round(share * 100);
  if (value === 0) return 'as usual';
  return `${value > 0 ? '+' : '−'}${Math.abs(value)} %`;
}
