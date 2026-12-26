import { fireEvent, screen } from '@testing-library/react';
import { afterEach, beforeEach, expect, it } from 'vitest';
import { addDays, dayTitle } from '../data/format';
import { openApp, resetSession, signInAs, stubApi } from '../test/app';
import { TODAY } from '../test/days';
import type { GroupDay } from './api';

beforeEach(() => signInAs('manager'));
afterEach(resetSession);

function makeDay(daysAgo: number, active: number | null): GroupDay {
  const known = active !== null;
  return {
    date: addDays(TODAY, -daysAgo),
    enough: known,
    people: known ? 6 : null,
    active_min: active,
    longest_min: known ? 90 : null,
    breaks: known ? 2.5 : null,
    after_hours_min: known ? 0 : null,
  };
}

function open(days: GroupDay[]) {
  stubApi({ '/team/trend': [200, { name: 'Test team', members: 6, min_people: 5, days }] });
  openApp('/team');
}

it('compares two weeks and shows one day', async () => {
  open([makeDay(8, 100), makeDay(1, 120), makeDay(0, 120)]);
  expect(
    await screen.findByRole('heading', { name: 'The team works more than the week before' }),
  ).toBeVisible();
  const title = dayTitle(addDays(TODAY, -1));
  fireEvent.click(screen.getByRole('button', { name: `${title}: active time 2 h, 6 people` }));
  fireEvent.click(screen.getByText('Breaks'));
  expect(screen.getByText(`${title}: breaks a day 2.5, 6 people`)).toBeVisible();
});

it('hides small groups (FR-22)', async () => {
  open([makeDay(0, null)]);
  expect(
    await screen.findByRole('heading', { name: 'Not enough people to show data' }),
  ).toBeVisible();
  expect(
    screen.getByRole('button', { name: `${dayTitle(TODAY)}: not enough people to show data` }),
  ).toBeInTheDocument();
});
