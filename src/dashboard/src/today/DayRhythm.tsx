import { duration } from './format';
import styles from './today.module.css';

interface Props {
  sessions: number[];
  breaks: number[];
}

/** Sessions and breaks of the day in order. The width of a part is its length (FR-18). */
export function DayRhythm({ sessions, breaks }: Props) {
  const parts = sessions.flatMap((minutes, i) => {
    const pause = breaks[i];
    const session = { kind: 'session', minutes };
    return pause === undefined ? [session] : [session, { kind: 'break', minutes: pause }];
  });
  return (
    <section className="card">
      <h2>Work and breaks</h2>
      <ol className={styles.rhythm} aria-label="Sessions and breaks in order">
        {parts.map(({ kind, minutes }, i) => {
          const label = `${kind === 'session' ? 'Work' : 'Break'}, ${duration(minutes)}`;
          return (
            <li
              key={i}
              className={kind === 'session' ? styles.session : styles.break}
              style={{ flexGrow: minutes }}
              title={label}
              aria-label={label}
            />
          );
        })}
      </ol>
      <ul className={styles.legend}>
        <li>
          <i className={styles.session} /> Work, longest {duration(Math.max(...sessions))}
        </li>
        <li>
          <i className={styles.break} />
          {breaks.length > 0
            ? ` Break, longest ${duration(Math.max(...breaks))}`
            : ' No breaks yet'}
        </li>
      </ul>
    </section>
  );
}
