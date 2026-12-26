import type { Day } from '../data/api';
import { duration } from '../data/format';
import { daysBefore, rangeOf } from '../data/usual';
import styles from './DayFacts.module.css';

export const longest = (day: Day) => Math.max(0, ...day.session_lengths_min);

export function DayFacts({ days, day }: { days: Day[]; day: Day }) {
  const before = daysBefore(days, day.date);
  const facts = [
    { name: 'Active time', of: (d: Day) => d.active_min, text: duration },
    { name: 'Longest without a break', of: longest, text: duration },
    { name: 'Breaks', of: (d: Day) => d.break_lengths_min.length, text: String },
  ];
  return (
    <dl className={styles.facts}>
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
  );
}
