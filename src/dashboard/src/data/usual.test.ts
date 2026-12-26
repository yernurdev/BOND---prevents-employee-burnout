import { expect, it } from 'vitest';
import { makeDay, makeDays, TODAY } from '../test/days';
import { biggestChanges, daysBefore, percent, rangeOf } from './usual';

it('needs 5 days for the usual range', () => {
  expect(rangeOf([10, 10, 10, 10])).toBeNull();
  expect(rangeOf([10, 10, 10, 10, 10])).toEqual({ mean: 10, low: 9.5, high: 10.5 });
});

it('compares only with earlier days that have enough data', () => {
  const days = [
    makeDay(40),
    makeDay(3),
    makeDay(2, {}, { enough_data: false }),
    makeDay(1),
    makeDay(0),
  ];
  expect(daysBefore(days, TODAY)).toEqual([makeDay(3), makeDay(1)]);
});

it('puts the biggest change first (FR-30)', () => {
  const days = makeDays({ keys_per_min: 54, correction_rate: 0.12, flight_ms: 202 });
  const changes = biggestChanges(days, days[6] ?? makeDay(0));
  expect(changes.map((c) => [c.signal.key, percent(c.share)])).toEqual([
    ['correction_rate', '+50 %'],
    ['keys_per_min', '−10 %'],
  ]);
});
