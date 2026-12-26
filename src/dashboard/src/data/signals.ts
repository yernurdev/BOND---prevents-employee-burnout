import { number } from './format';
import type { Signals } from './api';

export type SignalKey = keyof Signals;

export interface SignalInfo {
  key: SignalKey;
  label: string;
  about: string;
  more: string;
  less: string;
  format: (value: number) => string;
}

export const SIGNALS: SignalInfo[] = [
  {
    key: 'keys_per_min',
    label: 'Typing speed',
    about: 'Keys per minute. Which keys is never recorded.',
    more: 'You typed faster than usual',
    less: 'You typed slower than usual',
    format: (v) => `${number(v)} keys/min`,
  },
  {
    key: 'correction_rate',
    label: 'Corrections',
    about: 'Share of Backspace and Delete among all keys.',
    more: 'You corrected more than usual',
    less: 'You corrected less than usual',
    format: (v) => `${number(v * 100, 1)} %`,
  },
  {
    key: 'flight_ms',
    label: 'Pause between keys',
    about: 'Time from letting go of one key to pressing the next.',
    more: 'Your pauses between keys were longer than usual',
    less: 'Your pauses between keys were shorter than usual',
    format: (v) => `${number(v)} ms`,
  },
  {
    key: 'dwell_ms',
    label: 'Key hold',
    about: 'How long a key stays down.',
    more: 'You held keys longer than usual',
    less: 'You held keys shorter than usual',
    format: (v) => `${number(v)} ms`,
  },
  {
    key: 'window_switches',
    label: 'Window switches',
    about: 'How often you changed the window in 5 minutes. Which one is never recorded.',
    more: 'You switched windows more than usual',
    less: 'You switched windows less than usual',
    format: (v) => `${number(v, 1)} per 5 min`,
  },
  {
    key: 'mouse_speed_px_s',
    label: 'Mouse speed',
    about: 'How fast the mouse goes while it is moving.',
    more: 'Your mouse was faster than usual',
    less: 'Your mouse was slower than usual',
    format: (v) => `${number(v)} px/s`,
  },
  {
    key: 'mouse_direction_changes',
    label: 'Mouse turns',
    about: 'Sharp turns of the mouse in 5 minutes.',
    more: 'You turned the mouse more than usual',
    less: 'You turned the mouse less than usual',
    format: (v) => `${number(v)} per 5 min`,
  },
];

export function findSignal(key: string | null): SignalInfo {
  const found = SIGNALS.find((signal) => signal.key === key) ?? SIGNALS[0];
  if (!found) throw new Error('no signals');
  return found;
}
