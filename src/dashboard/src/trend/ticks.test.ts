import { expect, it } from 'vitest';
import { niceTicks } from './ticks';

it('gives round numbers around the values', () => {
  expect(niceTicks([80, 88])).toEqual([75, 80, 85, 90, 95]);
  expect(niceTicks([0.076, 0.115])).toEqual([0.04, 0.06, 0.08, 0.1, 0.12, 0.14]);
  expect(niceTicks([])).toEqual([]);
});
