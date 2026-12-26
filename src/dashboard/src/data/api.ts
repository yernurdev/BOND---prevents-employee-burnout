import { keepPreviousData, useQuery } from '@tanstack/react-query';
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

export interface Day {
  date: string;
  active_min: number;
  session_lengths_min: number[];
  break_lengths_min: number[];
  enough_data: boolean;
  signals: Signals;
}

export interface DayWindow extends Signals {
  start: string;
  active_seconds: number;
  insufficient: boolean;
}

const EVERY_MINUTE = 60_000;

export const getDays = (to: string, days: number) =>
  authorizedRequest<{ days: Day[] }>(`/me/trend?to=${to}&days=${days}`).then((r) => r.days);

export const getWindows = (day: string) =>
  authorizedRequest<{ windows: DayWindow[] }>(`/me/windows?date=${day}`).then((r) => r.windows);

/** 60 days: 30 for the chart and what came before them for the usual range. */
export function useDays(today: string) {
  return useQuery({
    queryKey: ['days', today],
    queryFn: () => getDays(today, 60),
    refetchInterval: EVERY_MINUTE,
  });
}

export function useWindows(day: string) {
  return useQuery({
    queryKey: ['windows', day],
    queryFn: () => getWindows(day),
    refetchInterval: EVERY_MINUTE,
    placeholderData: keepPreviousData,
  });
}
