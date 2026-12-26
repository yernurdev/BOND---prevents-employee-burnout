import { Segmented } from 'antd';
import { type KeyboardEvent, type PointerEvent, useState } from 'react';
import type { DayWindow } from '../data/api';
import { clock, duration } from '../data/format';
import { findSignal, type SignalKey } from '../data/signals';
import styles from './DayRibbon.module.css';

const WINDOW_MS = 5 * 60_000;
const HOUR_MS = 60 * 60_000;
const LABELED_BREAK_MS = 15 * 60_000;

type Metric = 'activity' | SignalKey;

const METRICS: { value: Metric; label: string }[] = [
  { value: 'activity', label: 'Activity' },
  { value: 'keys_per_min', label: 'Typing' },
  { value: 'correction_rate', label: 'Corrections' },
  { value: 'mouse_speed_px_s', label: 'Mouse' },
  { value: 'window_switches', label: 'Switches' },
];

const at = (window: DayWindow) => new Date(window.start).getTime();

/** The day on a real time axis, one bar for 5 minutes. */
export function DayRibbon({ windows }: { windows: DayWindow[] }) {
  const [metric, setMetric] = useState<Metric>('activity');
  const [picked, setPicked] = useState<string | null>(null);
  const first = windows[0];
  const last = windows[windows.length - 1];
  if (!first || !last) return null;

  const from = Math.floor(at(first) / HOUR_MS) * HOUR_MS;
  const to = Math.max(Math.ceil((at(last) + WINDOW_MS) / HOUR_MS) * HOUR_MS, from + 2 * HOUR_MS);
  const place = (time: number) => ((time - from) / (to - from)) * 100;
  const valueOf = (window: DayWindow) =>
    metric === 'activity' ? window.active_seconds : (window[metric] ?? 0);
  const highest = Math.max(...windows.map(valueOf), metric === 'activity' ? 300 : 0) || 1;

  const hours = (to - from) / HOUR_MS;
  const step = hours > 10 ? 2 : 1;
  const ticks = Array.from(
    { length: Math.floor(hours / step) + 1 },
    (_, i) => from + i * step * HOUR_MS,
  );

  const breaks = windows.slice(1).flatMap((window, i) => {
    const start = at(windows[i] ?? window) + WINDOW_MS;
    const length = at(window) - start;
    return length >= LABELED_BREAK_MS ? [{ start, length }] : [];
  });

  const selected = windows.find((window) => window.start === picked) ?? null;

  function pick(event: PointerEvent<HTMLDivElement>) {
    const box = event.currentTarget.getBoundingClientRect();
    const time = from + ((event.clientX - box.left) / box.width) * (to - from);
    const hit = windows.find((window) => time >= at(window) && time < at(window) + WINDOW_MS);
    setPicked(hit?.start ?? null);
  }

  function move(event: KeyboardEvent) {
    const delta = { ArrowLeft: -1, ArrowRight: 1 }[event.key];
    if (delta === undefined) return;
    event.preventDefault();
    const index = windows.findIndex((window) => window.start === picked);
    const next = index < 0 ? 0 : Math.min(Math.max(index + delta, 0), windows.length - 1);
    setPicked(windows[next]?.start ?? null);
  }

  return (
    <div className={styles.ribbon}>
      <div className={styles.top}>
        <Segmented
          className={styles.metrics}
          options={METRICS}
          value={metric}
          onChange={setMetric}
          aria-label="Show"
        />
        <p className={styles.readout} aria-live="polite">
          {selected ? describe(selected) : 'Pick a bar to see those 5 minutes.'}
        </p>
      </div>
      <div
        className={styles.plot}
        role="group"
        aria-label={`${windows.length} active 5-minute windows. Use the arrow keys to read them.`}
        tabIndex={0}
        onPointerMove={pick}
        onPointerDown={pick}
        onPointerLeave={() => setPicked(null)}
        onKeyDown={move}
      >
        {breaks.map(({ start, length }) => (
          <span
            key={start}
            className={styles.break}
            style={{ left: `${place(start)}%`, width: `${place(from + length)}%` }}
          >
            {duration(Math.round(length / 60_000))} break
          </span>
        ))}
        {windows.map((window) => (
          <i
            key={window.start}
            className={styles.bar}
            data-picked={window.start === picked}
            style={{
              left: `${place(at(window))}%`,
              width: `calc(${place(from + WINDOW_MS)}% - 2px)`,
              height: `${Math.max((valueOf(window) / highest) * 100, 3)}%`,
            }}
          />
        ))}
      </div>
      <div className={styles.axis} aria-hidden>
        {ticks.map((tick) => (
          <span key={tick} style={{ left: `${place(tick)}%` }}>
            {clock(new Date(tick).toISOString())}
          </span>
        ))}
      </div>
    </div>
  );
}

function describe(window: DayWindow): string {
  const parts = [`${clock(window.start)}: active ${activeTime(window.active_seconds)}`];
  if (!window.insufficient) {
    for (const key of ['keys_per_min', 'correction_rate'] as const) {
      const value = window[key];
      const { label, format } = findSignal(key);
      if (value !== null) parts.push(`${label.toLowerCase()} ${format(value)}`);
    }
  }
  return parts.join(', ');
}

function activeTime(seconds: number): string {
  return seconds < 60 ? `${seconds} s` : `${Math.floor(seconds / 60)} min ${seconds % 60} s`;
}
