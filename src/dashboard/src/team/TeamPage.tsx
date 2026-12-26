import { Alert, Button, Segmented, Skeleton } from 'antd';
import { useState } from 'react';
import { addDays, dayTitle, duration, number, shortDate, toDay } from '../data/format';
import { usePageTitle } from '../usePageTitle';
import { type GroupDay, type Team, useTeam } from './api';
import styles from './TeamPage.module.css';

type Metric = 'active_min' | 'longest_min' | 'breaks';

const METRICS: { value: Metric; label: string; name: string; text: (v: number) => string }[] = [
  {
    value: 'active_min',
    label: 'Active time',
    name: 'Active time',
    text: (v) => duration(Math.round(v)),
  },
  {
    value: 'longest_min',
    label: 'Longest stretch',
    name: 'Longest without a break',
    text: (v) => duration(Math.round(v)),
  },
  { value: 'breaks', label: 'Breaks', name: 'Breaks a day', text: (v) => number(v, 1) },
];

export function TeamPage() {
  usePageTitle('Team');
  const today = toDay(new Date());
  const { data: team, isError, isPending, refetch } = useTeam(today);
  return (
    <div className={styles.page}>
      {isError && (
        <Alert
          type="warning"
          showIcon
          title="The server does not answer."
          action={<Button onClick={() => void refetch()}>Try again</Button>}
        />
      )}
      {isPending && <Skeleton active paragraph={{ rows: 10 }} />}
      {team && <Overview team={team} today={today} />}
    </div>
  );
}

function Overview({ team, today }: { team: Team; today: string }) {
  const [metric, setMetric] = useState<Metric>('active_min');
  const [picked, setPicked] = useState<string | null>(null);
  const shown = METRICS.find((m) => m.value === metric) ?? METRICS[0];
  if (!shown) return null;

  const dates = Array.from({ length: 28 }, (_, i) => addDays(today, i - 27));
  const byDate = new Map(team.days.map((d) => [d.date, d]));
  const highest = Math.max(...team.days.map((d) => d[metric] ?? 0)) || 1;
  const weekAgo = addDays(today, -6);
  const thisWeek = team.days.filter((d) => d.date >= weekAgo);
  const before = team.days.filter((d) => d.date < weekAgo && d.date >= addDays(weekAgo, -7));
  const [title, text] = headline(team, thisWeek, before);
  const day = byDate.get(picked ?? '');

  return (
    <>
      <section className="hero">
        <p className={styles.name}>
          {team.name}, {team.members} {team.members === 1 ? 'person' : 'people'}
        </p>
        <div>
          <h1>{title}</h1>
          <p className="heroText">{text}</p>
        </div>
        {team.days.length > 0 && (
          <div className={styles.chart}>
            <div className={styles.top}>
              <Segmented
                className={styles.metrics}
                aria-label="Show"
                options={METRICS.map(({ value, label }) => ({ value, label }))}
                value={metric}
                onChange={setMetric}
              />
              <p className="heroText" aria-live="polite">
                {picked ? describe(picked, day, shown) : 'Pick a day to see its average.'}
              </p>
            </div>
            <div className={styles.bars} onPointerLeave={() => setPicked(null)}>
              {dates.map((date) => {
                const found = byDate.get(date);
                const value = found?.[metric];
                return (
                  <button
                    key={date}
                    type="button"
                    aria-label={describe(date, found, shown)}
                    data-hidden={found && !found.enough}
                    onPointerEnter={() => setPicked(date)}
                    onFocus={() => setPicked(date)}
                    onClick={() => setPicked(date)}
                  >
                    <i style={{ height: value ? `${(value / highest) * 100}%` : undefined }} />
                  </button>
                );
              })}
            </div>
            <div className={styles.axis} aria-hidden>
              {[0, 7, 14, 21, 27].map((i) => (
                <span key={i}>{shortDate(dates[i] ?? today)}</span>
              ))}
            </div>
          </div>
        )}
      </section>

      <div className={styles.columns}>
        <section>
          <h2>Last 7 days</h2>
          <table className={styles.table}>
            <thead>
              <tr>
                <th>Average per person</th>
                <th>Last 7 days</th>
                <th>7 days before</th>
              </tr>
            </thead>
            <tbody>
              {METRICS.map(({ value, name, text: format }) => (
                <tr key={value}>
                  <td>{name}</td>
                  <td>{show(average(thisWeek, value), format)}</td>
                  <td>{show(average(before, value), format)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
        <section className="note">
          <h2>What you do not see</h2>
          <p>
            Names or numbers of one person. A day with fewer than {team.min_people} active people is
            hidden.
          </p>
          <p>Risk levels are not counted yet, so this page shows only work and rest.</p>
        </section>
      </div>
    </>
  );
}

export function average(days: GroupDay[], metric: Metric): number | null {
  const values = days.map((d) => d[metric]).filter((v) => v !== null);
  return values.length ? values.reduce((sum, v) => sum + v, 0) / values.length : null;
}

const show = (value: number | null, format: (v: number) => string) =>
  value === null ? 'Not enough people' : format(value);

function describe(date: string, day: GroupDay | undefined, metric: (typeof METRICS)[number]) {
  if (!day) return `${dayTitle(date)}: nobody was active`;
  const value = day[metric.value];
  if (value === null) return `${dayTitle(date)}: not enough people to show data`;
  return `${dayTitle(date)}: ${metric.name.toLowerCase()} ${metric.text(value)}, ${day.people} people`;
}

function headline(team: Team, thisWeek: GroupDay[], before: GroupDay[]): [string, string] {
  if (team.days.length === 0) {
    return ['No team data yet', 'It appears when people in the team start the BOND agent.'];
  }
  const now = average(thisWeek, 'active_min');
  if (now === null) {
    return [
      'Not enough people to show data',
      `At least ${team.min_people} people have to be active on the same day.`,
    ];
  }
  const text = `On average ${duration(Math.round(now))} of active time a day per person in the last 7 days.`;
  const old = average(before, 'active_min');
  if (old === null) return ['Your team this week', text];
  const change = now / old - 1;
  if (Math.abs(change) < 0.05) return ['The team works about as much as the week before', text];
  return [`The team works ${change > 0 ? 'more' : 'less'} than the week before`, text];
}
