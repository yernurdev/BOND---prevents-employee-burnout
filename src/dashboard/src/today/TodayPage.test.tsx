import { fireEvent, screen, waitFor, within } from '@testing-library/react';
import { afterEach, beforeEach, expect, it } from 'vitest';
import { queryClient } from '../api/queryClient';
import { openApp, resetSession, signInAs, stubApi } from '../test/app';
import { addDays, toDay } from './format';
import type { Summary } from './summary';

const TODAY = toDay(new Date());

const SUMMARY: Summary = {
  date: TODAY,
  updated_at: '2026-12-28T10:10:02Z',
  active_min: 80,
  session_lengths_min: [50, 30],
  break_lengths_min: [10],
  after_hours_min: 20,
  category_min: { Communication: 20, Development: 60, Browser: 0 },
  enough_data: true,
  signals: {
    keys_per_min: 58.2,
    dwell_ms: 96.1,
    flight_ms: 204.7,
    correction_rate: 0.083,
    mouse_speed_px_s: 1412,
    mouse_direction_changes: 37,
    window_switches: null,
  },
  calibration: { days: 3, days_needed: 5 },
};

const EMPTY: Summary = {
  ...SUMMARY,
  updated_at: null,
  active_min: 0,
  session_lengths_min: [],
  break_lengths_min: [],
  after_hours_min: 0,
  category_min: null,
  enough_data: false,
};

beforeEach(() => signInAs('employee'));
afterEach(resetSession);

function valueOf(name: string) {
  return screen.getByText(name).nextElementSibling?.textContent;
}

it('shows the numbers of the day (FR-18)', async () => {
  stubApi({ [`/me/summary?date=${TODAY}`]: [200, SUMMARY] });
  openApp('/today');
  expect(await screen.findByText('Calibrating')).toBeVisible();
  expect(screen.getByText('3 of 5 days')).toBeVisible();
  expect(valueOf('Active time')).toBe('1 h 20 min');
  expect(valueOf('Work sessions')).toBe('2');
  expect(valueOf('Breaks')).toBe('1');
  expect(valueOf('After hours')).toBe('20 min');
  expect(valueOf('Corrections')).toBe('8.3 %');
  expect(valueOf('Mouse speed')).toBe('1,412 px/s');
  expect(valueOf('Window switches')).toBe('Not collected');
  expect(valueOf('Development')).toBe('1 h');
  expect(screen.queryByText('Browser')).toBeNull();
  const rhythm = within(screen.getByRole('list', { name: /Sessions and breaks/ }));
  expect(rhythm.getAllByRole('listitem').map((item) => item.title)).toEqual([
    'Work, 50 min',
    'Break, 10 min',
    'Work, 30 min',
  ]);
});

it.each<[string, Partial<Summary>]>([
  ['Not enough data', { enough_data: false }],
  ['Usual rhythm known', { calibration: { days: 5, days_needed: 5 } }],
])('says "%s"', async (label, change) => {
  stubApi({ '/me/summary': [200, { ...SUMMARY, ...change }] });
  openApp('/today');
  expect(await screen.findByText(label)).toBeVisible();
});

it('shows no numbers for a day without data', async () => {
  stubApi({ '/me/summary': [200, EMPTY] });
  openApp('/today');
  expect(await screen.findByText('No data')).toBeVisible();
  expect(screen.queryByText('Active time')).toBeNull();
});

it('opens earlier days but not the future', async () => {
  const fetch = stubApi({ '/me/summary': [200, EMPTY] });
  openApp('/today');
  expect(screen.getByRole('button', { name: 'Next day' })).toBeDisabled();
  fireEvent.click(screen.getByRole('button', { name: 'Previous day' }));
  await waitFor(() =>
    expect(fetch.mock.lastCall?.[0]).toMatch(new RegExp(`date=${addDays(TODAY, -1)}$`)),
  );
  fireEvent.click(screen.getByRole('button', { name: 'Next day' }));
  expect(await screen.findByRole('heading', { level: 1, name: 'My day' })).toBeVisible();
});

it('keeps the last numbers when the server stops answering', async () => {
  let online = true;
  stubApi({ '/me/summary': () => (online ? [200, SUMMARY] : [400, {}]) });
  openApp('/today');
  await screen.findByText('Calibrating');
  online = false;
  await queryClient.refetchQueries();
  expect(await screen.findByText(/last known numbers/)).toBeVisible();
  expect(screen.getByText('Calibrating')).toBeVisible();
});
