import { act, fireEvent, screen } from '@testing-library/react';
import { afterEach, beforeEach, expect, it } from 'vitest';
import { queryClient } from '../api/queryClient';
import { addDays, dayTitle } from '../data/format';
import { endRest } from '../rest/rest';
import { makeDay, makeDays, makeWindow, TODAY } from '../test/days';
import { openApp, resetSession, signInAs, stubApi } from '../test/app';

const windows = [makeWindow('09:00'), makeWindow('09:05', 72), makeWindow('10:00')];

beforeEach(() => signInAs('employee'));
afterEach(() => {
  resetSession();
  endRest();
});

function open(days = makeDays()) {
  const fetch = stubApi({ '/me/trend': [200, { days }], '/me/windows': [200, { windows }] });
  openApp('/today');
  return fetch;
}

it('shows the numbers of the day (FR-18)', async () => {
  open();
  expect(await screen.findByRole('heading', { name: 'A usual day so far' })).toBeVisible();
  expect(screen.getByText('Active time').nextSibling).toHaveTextContent(
    '1 h 20 minusually 1 h 20 min',
  );
  expect(screen.getByText('Longest without a break').nextSibling).toHaveTextContent('50 min');
  expect(screen.getByRole('link', { name: /Typing speed/ })).toHaveTextContent('60 keys/min');
  expect(screen.getByRole('link', { name: /Window switches/ })).toHaveTextContent('Not collected');
});

it('says what changed most (FR-30)', async () => {
  open(makeDays({ correction_rate: 0.12 }));
  expect(
    await screen.findByRole('heading', { name: 'You corrected more than usual today' }),
  ).toBeVisible();
  expect(screen.getByText('Corrections +50 %, compared with 6 earlier days.')).toBeVisible();
});

it.each([
  ['BOND is learning your usual rhythm', [makeDay(1), makeDay(0)]],
  ['Not enough data yet today', [makeDay(0, {}, { enough_data: false })]],
  ['Nothing recorded today yet', [makeDay(1)]],
  ['Welcome to BOND', []],
])('says "%s"', async (title, days) => {
  open(days);
  expect(await screen.findByRole('heading', { name: title })).toBeVisible();
});

it('reads the windows with the keyboard', async () => {
  open();
  const plot = await screen.findByRole('group', { name: /3 active 5-minute windows/ });
  fireEvent.keyDown(plot, { key: 'ArrowRight' });
  fireEvent.keyDown(plot, { key: 'ArrowRight' });
  expect(screen.getByText(/^09:05: active 3 min 20 s, typing speed 72 keys\/min/)).toBeVisible();
});

it('opens another day from the week, but not the future', async () => {
  const fetch = open();
  const yesterday = addDays(TODAY, -1);
  fireEvent.click(
    await screen.findByRole('button', { name: new RegExp(`^${dayTitle(yesterday)}`) }),
  );
  // yesterday has 5 days before it
  expect(await screen.findByRole('heading', { name: 'A usual day' })).toBeVisible();
  expect(fetch.mock.calls.map(([url]) => url).join()).toContain(`date=${yesterday}`);
  expect(screen.getByRole('button', { name: 'Week after' })).toBeDisabled();
});

it('starts and ends a break', async () => {
  open();
  fireEvent.click(await screen.findByRole('button', { name: 'Take a break' }));
  fireEvent.click(await screen.findByText('5 minutes'));
  expect(await screen.findByText(/^(5:00|4:59)$/)).toBeVisible();
  fireEvent.click(screen.getByRole('button', { name: 'End break' }));
  expect(screen.queryByText(/Look away/)).toBeNull();
});

it('keeps the last numbers when the server stops answering', async () => {
  let online = true;
  stubApi({
    '/me/trend': () => (online ? [200, { days: makeDays() }] : [400, {}]),
    '/me/windows': [200, { windows }],
  });
  openApp('/today');
  await screen.findByText('Active time');
  online = false;
  await act(() => queryClient.refetchQueries());
  expect(await screen.findByText(/last known numbers/)).toBeVisible();
  expect(screen.getByText('Active time')).toBeVisible();
});

it('goes a week back to the last day with data', async () => {
  open([makeDay(9), ...makeDays()]);
  fireEvent.click(await screen.findByRole('button', { name: 'Week before' }));
  expect(screen.getByRole('button', { pressed: true })).toHaveAccessibleName(
    new RegExp(`^${dayTitle(addDays(TODAY, -9))}`),
  );
});
