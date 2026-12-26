import { act, fireEvent, screen } from '@testing-library/react';
import { afterEach, beforeEach, expect, it } from 'vitest';
import { dayTitle } from '../data/format';
import { makeDay, makeDays, TODAY } from '../test/days';
import { openApp, resetSession, signInAs, stubApi } from '../test/app';

beforeEach(() => signInAs('employee'));
afterEach(resetSession);

function open(path: string) {
  const days = [makeDay(20, { keys_per_min: 61 }), ...makeDays({ keys_per_min: 40 })];
  stubApi({ '/me/trend': [200, { days }], '/me/windows': [200, { windows: [] }] });
  openApp(path);
}

it('shows 30 or 7 days (FR-17)', async () => {
  open('/trend');
  expect(await screen.findAllByRole('row')).toHaveLength(9);
  expect(screen.getByText(/1 day was outside it/)).toBeVisible();
  fireEvent.click(screen.getByText('7 days'));
  expect(screen.getAllByRole('row')).toHaveLength(8);
});

it('switches the signal', async () => {
  open('/trend?signal=correction_rate');
  expect(await screen.findByRole('button', { name: 'Corrections' })).toHaveAttribute(
    'aria-pressed',
    'true',
  );
  fireEvent.click(screen.getByRole('button', { name: 'Window switches' }));
  expect(await screen.findByText(/no data for this signal/)).toBeVisible();
});

it('opens the day', async () => {
  open('/trend');
  fireEvent.click(await screen.findByRole('link', { name: dayTitle(TODAY) }));
  expect(
    await screen.findByRole('heading', { name: 'You typed slower than usual today' }),
  ).toBeVisible();
});

it('keeps the signal when the period changes right after it', async () => {
  open('/trend');
  const corrections = await screen.findByRole('button', { name: 'Corrections' });
  const week = screen.getByText('7 days');
  act(() => {
    corrections.click();
    week.click();
  });
  expect(corrections).toHaveAttribute('aria-pressed', 'true');
  expect(screen.getAllByRole('row')).toHaveLength(8);
});
