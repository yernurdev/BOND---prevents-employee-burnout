import type { Day } from '../data/api';
import { addDays, dayTitle, duration, weekday } from '../data/format';
import styles from './WeekStrip.module.css';

interface Props {
  days: Day[];
  today: string;
  day: string;
  onOpen: (day: string) => void;
}

const FULL_MINUTES = 300;

/** Seven days that end with today, or with the opened day if it is older. */
export function WeekStrip({ days, today, day, onOpen }: Props) {
  const last = day >= addDays(today, -6) ? today : day;
  const week = Array.from({ length: 7 }, (_, i) => addDays(last, i - 6));
  // weekends are often empty, so land on a day that has something
  const openWeek = (end: string) =>
    onOpen(days.findLast((d) => d.date <= end && d.date > addDays(end, -7))?.date ?? end);
  return (
    <div className={styles.week}>
      <button
        className={styles.arrow}
        aria-label="Week before"
        onClick={() => openWeek(addDays(last, -7))}
      >
        ‹
      </button>
      {week.map((date) => {
        const minutes = days.find((d) => d.date === date)?.active_min ?? 0;
        return (
          <button
            key={date}
            className={styles.day}
            aria-pressed={date === day}
            aria-label={`${dayTitle(date)}, ${minutes ? `active ${duration(minutes)}` : 'no data'}`}
            onClick={() => onOpen(date)}
          >
            <i style={{ height: `${Math.min(minutes / FULL_MINUTES, 1) * 100}%` }} />
            <span>{weekday(date)}</span>
            <b>{Number(date.slice(8))}</b>
          </button>
        );
      })}
      <button
        className={styles.arrow}
        aria-label="Week after"
        disabled={last === today}
        onClick={() => openWeek(addDays(last, 7) > today ? today : addDays(last, 7))}
      >
        ›
      </button>
    </div>
  );
}
