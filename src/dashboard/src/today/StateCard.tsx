import type { Summary } from './summary';
import { dayState } from './summary';
import styles from './today.module.css';

const TEXT = {
  empty: {
    label: 'No data',
    title: 'Nothing was recorded on this day.',
    text: 'If you worked, check that the BOND agent is running on your computer.',
  },
  insufficient: {
    label: 'Not enough data',
    title: 'Too little input to say anything about this day.',
    text: 'Days of reading and meetings look like this. They do not count for or against you.',
  },
  calibrating: {
    label: 'Calibrating',
    title: 'BOND is learning your usual rhythm.',
    text: 'You are compared only with your own usual days, so it needs a few of them first.',
  },
  ready: {
    label: 'Usual rhythm known',
    title: 'Here is your day in numbers.',
    text: 'The level of the day will appear here when the comparison with your usual days is ready.',
  },
};

export function StateCard({ summary }: { summary: Summary }) {
  const state = dayState(summary);
  const { label, title, text } = TEXT[state];
  const { days, days_needed: needed } = summary.calibration;
  return (
    <section className={`card ${styles.state}`} data-state={state}>
      <div className={styles.blobWrap} aria-hidden>
        <div className={styles.blob} />
      </div>
      <div>
        <span className={styles.pill}>{label}</span>
        <h2 className={styles.stateTitle}>{title}</h2>
        <p className="muted">{text}</p>
        {state === 'calibrating' && (
          <div className={styles.progress}>
            <div className={styles.steps} aria-hidden>
              {Array.from({ length: needed }, (_, i) => (
                <i key={i} data-done={i < days} />
              ))}
            </div>
            <span>
              {days} of {needed} days
            </span>
          </div>
        )}
      </div>
    </section>
  );
}
