import { Alert, Button, Skeleton } from 'antd';
import { useState } from 'react';
import { CategoryList } from './CategoryList';
import { DayRhythm } from './DayRhythm';
import { addDays, dayTitle, duration, toDay } from './format';
import { SignalList } from './SignalList';
import { StateCard } from './StateCard';
import { type Summary, useSummary } from './summary';
import styles from './today.module.css';

export function TodayPage() {
  const today = toDay(new Date());
  // null means today, so the page moves to the new day by itself after midnight.
  const [chosen, setChosen] = useState<string | null>(null);
  const day = chosen ?? today;
  const { data, isError, isPending, refetch } = useSummary(day);

  function open(next: string) {
    setChosen(next >= today ? null : next);
  }

  return (
    <div className={styles.page}>
      <header className={styles.header}>
        <div>
          <h1>{day === today ? 'My day' : dayTitle(day)}</h1>
          <p className="muted">
            {day === today && dayTitle(day)}
            {data?.updated_at && ` · updated ${time(data.updated_at)}`}
          </p>
        </div>
        <div className={styles.days}>
          <Button aria-label="Previous day" onClick={() => open(addDays(day, -1))}>
            ←
          </Button>
          <Button disabled={day === today} onClick={() => open(today)}>
            Today
          </Button>
          <Button
            aria-label="Next day"
            disabled={day === today}
            onClick={() => open(addDays(day, 1))}
          >
            →
          </Button>
        </div>
      </header>

      {isError && (
        <Alert
          type="warning"
          showIcon
          title={
            data
              ? 'The server does not answer. These are the last known numbers.'
              : 'The server does not answer.'
          }
          action={<Button onClick={() => void refetch()}>Try again</Button>}
        />
      )}
      {isPending && <Skeleton active />}
      {data && <Day summary={data} />}

      <p className={`muted ${styles.note}`}>
        Only you see this page. The numbers are computed by an algorithm, and no decision about you
        is made from them automatically.
      </p>
    </div>
  );
}

function Day({ summary }: { summary: Summary }) {
  const { session_lengths_min: sessions, break_lengths_min: breaks } = summary;
  return (
    <>
      <StateCard summary={summary} />
      {summary.updated_at && (
        <>
          <dl className={styles.tiles}>
            <Tile name="Active time" value={duration(summary.active_min)} />
            <Tile name="Work sessions" value={String(sessions.length)} />
            <Tile name="Breaks" value={String(breaks.length)} />
            {/* The agent does not know the working hours yet, so 0 can also mean "not measured". */}
            {summary.after_hours_min > 0 && (
              <Tile name="After hours" value={duration(summary.after_hours_min)} />
            )}
          </dl>
          {sessions.length > 0 && <DayRhythm sessions={sessions} breaks={breaks} />}
          <div className={styles.columns}>
            <SignalList signals={summary.signals} />
            {summary.category_min && <CategoryList minutes={summary.category_min} />}
          </div>
        </>
      )}
    </>
  );
}

function Tile({ name, value }: { name: string; value: string }) {
  return (
    <div className={styles.tile}>
      <dt className="muted">{name}</dt>
      <dd>{value}</dd>
    </div>
  );
}

function time(iso: string): string {
  return new Date(iso).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
}
