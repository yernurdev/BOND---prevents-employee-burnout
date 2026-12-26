import { Link } from 'react-router-dom';
import type { Day } from '../data/api';
import { SIGNALS } from '../data/signals';
import { Spark } from '../data/Spark';
import { changeOf, percent } from '../data/usual';
import styles from './SignalList.module.css';

export function SignalList({ days, day }: { days: Day[]; day: Day }) {
  const recent = days.filter((d) => d.date <= day.date).slice(-14);
  return (
    <section>
      <h2>Your signals</h2>
      <ul className={styles.list}>
        {SIGNALS.map((signal) => {
          const value = day.signals[signal.key];
          const change = day.enough_data ? changeOf(days, day, signal) : null;
          return (
            <li key={signal.key}>
              <Link to={`/trend?signal=${signal.key}`} className={styles.row}>
                <span className={styles.name}>
                  {signal.label}
                  <small>{signal.about}</small>
                </span>
                <Spark values={recent.map((d) => d.signals[signal.key])} />
                <span className={styles.value}>
                  {value === null ? 'Not collected' : signal.format(value)}
                  {change && (
                    <small data-unusual={change.distance > 1}>{percent(change.share)}</small>
                  )}
                </span>
              </Link>
            </li>
          );
        })}
      </ul>
    </section>
  );
}
