import { expect, it } from 'vitest';

const files = import.meta.glob<string>(['./**/*.tsx', '!./**/*.test.tsx'], {
  query: '?raw',
  import: 'default',
  eager: true,
});

/** NFR-18: the interface speaks of rhythm and signals, not of illness. */
it('has no medical words', () => {
  expect(Object.keys(files).length).toBeGreaterThan(5);
  for (const [name, text] of Object.entries(files)) {
    expect(text, name).not.toMatch(/diagnos|burnout|burned out|depress|disorder|illness|symptom/i);
  }
});
