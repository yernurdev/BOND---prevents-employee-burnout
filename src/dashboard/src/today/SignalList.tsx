import { number } from './format';
import type { Signals } from './summary';
import styles from './today.module.css';

const ROWS: { key: keyof Signals; label: string; format: (value: number) => string }[] = [
  { key: 'keys_per_min', label: 'Typing speed', format: (v) => `${number(v)} keys/min` },
  { key: 'flight_ms', label: 'Time between keys', format: (v) => `${number(v)} ms` },
  { key: 'dwell_ms', label: 'Key hold time', format: (v) => `${number(v)} ms` },
  { key: 'correction_rate', label: 'Corrections', format: (v) => `${number(v * 100, 1)} %` },
  { key: 'mouse_speed_px_s', label: 'Mouse speed', format: (v) => `${number(v)} px/s` },
  {
    key: 'mouse_direction_changes',
    label: 'Mouse direction changes',
    format: (v) => `${number(v)} per 5 min`,
  },
  {
    key: 'window_switches',
    label: 'Window switches',
    format: (v) => `${number(v, 1)} per 5 min`,
  },
];

export function SignalList({ signals }: { signals: Signals }) {
  return (
    <section className="card">
      <h2>Your signals</h2>
      <p className="muted">Average of the day. How you typed, never what.</p>
      <dl className={styles.list}>
        {ROWS.map(({ key, label, format }) => {
          const value = signals[key];
          return (
            <div key={key}>
              <dt>{label}</dt>
              <dd className={value === null ? 'muted' : undefined}>
                {value === null ? 'Not collected' : format(value)}
              </dd>
            </div>
          );
        })}
      </dl>
    </section>
  );
}
