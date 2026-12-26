import type { Day } from '../data/api';
import { addDays, duration } from '../data/format';
import { RestButton } from '../rest/RestButton';
import { longest } from './DayFacts';
import styles from './Aside.module.css';

const LONG_STRETCH_MIN = 90; // FR-27

export function Aside({ days, day, isToday }: { days: Day[]; day: Day; isToday: boolean }) {
  const sum = (from: number, to: number) =>
    days
      .filter((d) => d.date > addDays(day.date, -from) && d.date <= addDays(day.date, -to))
      .reduce((total, d) => total + d.active_min, 0);
  const week = sum(7, 0);
  const before = sum(14, 7);
  return (
    <aside className={styles.aside}>
      {isToday && (
        <section className="note">
          <h2>Rest</h2>
          <p>
            {longest(day) >= LONG_STRETCH_MIN
              ? `You worked ${duration(longest(day))} in one go today. A short break helps.`
              : 'A few minutes away from the screen helps.'}
          </p>
          <RestButton />
        </section>
      )}
      <section>
        <h2>{isToday ? 'Your last 7 days' : 'The 7 days up to here'}</h2>
        <p className={styles.total}>{duration(week)}</p>
        <p className="muted">
          {before
            ? `of active time. ${compare(week, before)} in the 7 days before.`
            : 'of active time.'}
        </p>
      </section>
    </aside>
  );
}

function compare(now: number, before: number): string {
  const difference = Math.abs(now - before);
  if (difference < 0.05 * before) return 'About the same as';
  return `${duration(difference)} ${now > before ? 'more' : 'less'} than`;
}
