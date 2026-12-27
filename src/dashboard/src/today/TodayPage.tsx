import { Alert, Button, Skeleton } from 'antd';
import { useSearchParams } from 'react-router-dom';
import { type Day, useDays, useWindows } from '../data/api';
import { useCollection, useSetStopped } from '../data/collection';
import { canStart, StartBond } from '../data/StartBond';
import { clock, dayTitle, toDay, weekday } from '../data/format';
import { usePageTitle } from '../usePageTitle';
import { biggestChanges, daysBefore, DAYS_NEEDED, percent } from '../data/usual';
import { Aside } from './Aside';
import { DayFacts } from './DayFacts';
import { DayRibbon } from './DayRibbon';
import { Setup } from './Setup';
import { SignalList } from './SignalList';
import { WeekStrip } from './WeekStrip';
import styles from './TodayPage.module.css';

export function TodayPage() {
  usePageTitle('My day');
  const today = toDay(new Date());
  const [params, setParams] = useSearchParams();
  const asked = params.get('day');
  const day = asked && /^\d{4}-\d\d-\d\d$/.test(asked) && asked < today ? asked : today;
  const { data: days, isError, isPending, refetch } = useDays(today);
  const { data: windows } = useWindows(day);
  const { data: collection } = useCollection();
  const setStopped = useSetStopped();
  const lastWindow = windows?.[windows.length - 1];
  const current = days?.find((d) => d.date === day);
  const hasDays = !!days?.length; // without days Setup has the button

  return (
    <div className={styles.page}>
      {isError && (
        <Alert
          type="warning"
          showIcon
          title={
            days
              ? 'The server does not answer. These are the last known numbers.'
              : 'The server does not answer.'
          }
          action={<Button onClick={() => void refetch()}>Try again</Button>}
        />
      )}
      {collection?.stopped && (
        <Alert
          type="info"
          showIcon
          title="Collecting is stopped. Nothing new is recorded."
          action={
            <Button loading={setStopped.isPending} onClick={() => setStopped.mutate(false)}>
              Start again
            </Button>
          }
        />
      )}
      {collection && !collection.stopped && !collection.agent_online && hasDays && canStart() && (
        <Alert
          type="info"
          showIcon
          title="BOND is not running on your computer"
          description={<StartBond />}
        />
      )}
      {isPending && <Skeleton active paragraph={{ rows: 10 }} />}
      {days && (
        <>
          <section className="hero">
            <div className={styles.heroTop}>
              <p>
                {dayTitle(day)}
                {lastWindow && day === today && (
                  <span className={styles.updated}>last record at {clock(lastWindow.start)}</span>
                )}
              </p>
              {days.length > 0 && (
                <WeekStrip
                  days={days}
                  today={today}
                  day={day}
                  onOpen={(next) => setParams(next === today ? {} : { day: next })}
                />
              )}
            </div>
            <div className={styles.lead}>
              <Headline days={days} day={current} isToday={day === today} />
              {current && <DayFacts days={days} day={current} />}
            </div>
            {current && windows && <DayRibbon key={day} windows={windows} />}
          </section>
          {current && (
            <div className={styles.columns}>
              <SignalList days={days} day={current} />
              <Aside days={days} day={current} isToday={day === today} />
            </div>
          )}
          {days.length === 0 && <Setup />}
        </>
      )}
    </div>
  );
}

interface HeadlineProps {
  days: Day[];
  day: Day | undefined;
  isToday: boolean;
}

function Headline({ days, day, isToday }: HeadlineProps) {
  const [title, text] = headline(days, day, isToday);
  return (
    <div>
      <h1>{title}</h1>
      <p className="heroText">{text}</p>
    </div>
  );
}

function headline(days: Day[], day: Day | undefined, isToday: boolean): [string, string] {
  if (days.length === 0) {
    return ['Welcome to BOND', 'There is no data about you yet.'];
  }
  if (!day) {
    return isToday
      ? [
          'Nothing recorded today yet',
          'Is the BOND agent running on your computer? It sends the first numbers after 5 minutes.',
        ]
      : ['Nothing was recorded on this day', 'Pick another day above.'];
  }
  if (!day.enough_data) {
    return [
      isToday ? 'Not enough data yet today' : 'Too little input on this day',
      'BOND needs about an hour of typing and mouse work. A day of reading or meetings is not a bad day.',
    ];
  }
  const known = daysBefore(days, day.date).length;
  if (known < DAYS_NEEDED) {
    return [
      'BOND is learning your usual rhythm',
      `${known} of ${DAYS_NEEDED} days are ready. After that you will see what is different from your usual days.`,
    ];
  }
  const when = isToday ? 'today' : `on ${weekday(day.date, 'long')}`;
  const [first, ...others] = biggestChanges(days, day);
  if (!first) {
    return [
      `A usual day${isToday ? ' so far' : ''}`,
      `Everything is within your usual range, compared with ${known} earlier days.`,
    ];
  }
  const rest = others
    .slice(0, 2)
    .map((c) => `${c.signal.label.toLowerCase()} ${percent(c.share)}`)
    .join(', ');
  return [
    `${first.share > 0 ? first.signal.more : first.signal.less} ${when}`,
    `${first.signal.label} ${percent(first.share)}${rest && `, ${rest}`}, compared with ${known} earlier days.`,
  ];
}
