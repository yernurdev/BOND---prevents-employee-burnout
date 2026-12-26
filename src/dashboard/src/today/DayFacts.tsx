import type { Day } from '../data/api';
import { duration } from '../data/format';
import { daysBefore, rangeOf } from '../data/usual';
import { RestButton } from '../rest/RestButton';
import styles from './DayFacts.module.css';

const LONG_STRETCH_MIN = 90; // FR-27

const longest = (day: Day) => Math.max(0, ...day.session_lengths_min);

export function DayFacts({ days, day, isToday }: { days: Day[]; day: Day; isToday: boolean }) {
  const before = daysBefore(days, day.date);
  const facts = [
    { name: 'Active time', of: (d: Day) => d.active_min, text: duration },
    { name: 'Longest without a break', of: longest, text: duration },
    { name: 'Breaks', of: (d: Day) => d.break_lengths_min.length, text: String },
  ];
  return (
    <section className={styles.facts}>
      <h2>Work and rest</h2>
      <dl>
        {facts.map(({ name, of, text }) => {
          const usual = rangeOf(before.map(of));
          return (
            <div key={name}>
              <dt>{name}</dt>
              <dd>
                {text(of(day))}
                {usual && <small>usually {text(Math.round(usual.mean))}</small>}
              </dd>
            </div>
          );
        })}
      </dl>
      {isToday && (
        <div className={styles.rest}>
          <p>
            {longest(day) >= LONG_STRETCH_MIN
              ? `You worked ${duration(longest(day))} in one go today. A short break helps.`
              : 'A few minutes away from the screen helps.'}
          </p>
          <RestButton />
        </div>
      )}
    </section>
  );
}
