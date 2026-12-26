import { duration } from './format';
import styles from './today.module.css';

export function CategoryList({ minutes }: { minutes: Record<string, number> }) {
  const rows = Object.entries(minutes)
    .filter(([, value]) => value > 0)
    .sort((a, b) => b[1] - a[1]);
  const longest = rows[0]?.[1] ?? 1;
  return (
    <section className="card">
      <h2>Time by type of app</h2>
      <p className="muted">Only the type is known, not the app or the window.</p>
      <dl className={styles.list}>
        {rows.map(([name, value]) => (
          <div key={name}>
            <dt>{name}</dt>
            <dd>{duration(value)}</dd>
            <span className={styles.bar} style={{ width: `${(value / longest) * 100}%` }} />
          </div>
        ))}
      </dl>
    </section>
  );
}
