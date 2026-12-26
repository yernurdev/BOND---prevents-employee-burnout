import { expect, it } from 'vitest';
import { addDays, dayTitle, duration, toDay } from './format';

it('uses the local calendar', () => {
  expect(toDay(new Date(2026, 0, 5, 0, 1))).toBe('2026-01-05');
  expect(toDay(new Date(2026, 0, 5, 23, 59))).toBe('2026-01-05');
  expect(dayTitle('2026-12-28')).toMatch(/Monday.*28 December/);
});

it('moves over the end of a year', () => {
  expect(addDays('2026-12-31', 1)).toBe('2027-01-01');
  expect(addDays('2026-03-01', -1)).toBe('2026-02-28');
});

it.each([
  [0, '0 min'],
  [59, '59 min'],
  [60, '1 h'],
  [135, '2 h 15 min'],
])('writes %i minutes as %s', (minutes, text) => {
  expect(duration(minutes)).toBe(text);
});
