import { Alert, Button, Segmented, Skeleton } from 'antd';
import { useEffect, useRef } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import {
  Area,
  AreaChart,
  CartesianGrid,
  ReferenceArea,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { useDays } from '../data/api';
import { addDays, dayTitle, duration, shortDate, toDay } from '../data/format';
import { findSignal, SIGNALS } from '../data/signals';
import { usePageTitle } from '../usePageTitle';
import { niceTicks } from './ticks';
import { changeOf, percent, usualRange } from '../data/usual';
import styles from './TrendPage.module.css';

export function TrendPage() {
  usePageTitle('Trend');
  const today = toDay(new Date());
  const { data: days, isError, isPending, refetch } = useDays(today);
  const [params, setParams] = useSearchParams();
  const navigate = useNavigate();
  const signal = findSignal(params.get('signal'));
  const length = params.get('days') === '7' ? 7 : 30;

  // two quick clicks: the second one must not see the old address
  const latest = useRef(params);
  useEffect(() => {
    latest.current = params;
  }, [params]);
  function change(next: Record<string, string>) {
    latest.current = new URLSearchParams({ ...Object.fromEntries(latest.current), ...next });
    setParams(latest.current, { replace: true });
  }

  const open = (day: string) => void navigate(`/today?day=${day}`);

  const from = addDays(today, 1 - length);
  const shown = days?.filter((d) => d.date >= from) ?? [];
  const usual = days ? usualRange(days, today, signal.key) : null;
  const points = Array.from({ length }, (_, i) => {
    const date = addDays(from, i);
    const day = shown.find((d) => d.date === date);
    return { date, value: day?.enough_data ? day.signals[signal.key] : null };
  });
  const values = points.map((p) => p.value).filter((v) => v !== null);
  const ticks = niceTicks([...values, ...(usual ? [usual.low, usual.high] : [])]);
  const outside = usual ? values.filter((v) => v < usual.low || v > usual.high).length : 0;

  return (
    <div className={styles.page}>
      <header className={styles.header}>
        <div>
          <h1>Trend</h1>
          <p className="muted">{signal.about}</p>
        </div>
        <Segmented
          size="large"
          aria-label="Period"
          options={[
            { value: 7, label: '7 days' },
            { value: 30, label: '30 days' },
          ]}
          value={length}
          onChange={(value) => change({ days: String(value) })}
        />
      </header>
      <div className={styles.signals} role="group" aria-label="Signal">
        {SIGNALS.map(({ key, label }) => (
          <button
            key={key}
            aria-pressed={key === signal.key}
            onClick={() => change({ signal: key })}
          >
            {label}
          </button>
        ))}
      </div>
      {isError && (
        <Alert
          type="warning"
          showIcon
          title="The server does not answer."
          action={<Button onClick={() => void refetch()}>Try again</Button>}
        />
      )}
      {isPending && <Skeleton active />}
      {days && values.length === 0 && (
        <p>
          {shown.length > 0 ? (
            `There is no data for this signal in these ${length} days. Try another one.`
          ) : (
            <>
              There is no data yet. <Link to="/today">See how to connect your computer</Link>
            </>
          )}
        </p>
      )}
      {values.length > 0 && (
        <>
          <p className={styles.summary}>
            {usual
              ? `Your usual range is ${signal.format(usual.low)} to ${signal.format(usual.high)}. ${outside === 0 ? 'No day was' : outside === 1 ? '1 day was' : `${outside} days were`} outside it.`
              : 'Your usual range appears after 5 days with enough data.'}
          </p>
          <div className={styles.chart}>
            <ResponsiveContainer initialDimension={{ width: 900, height: 320 }}>
              <AreaChart
                data={points}
                margin={{ top: 8, right: 8, bottom: 0, left: 0 }}
                onClick={(state) => {
                  const point = points[Number(state.activeTooltipIndex)];
                  if (point && point.value !== null) open(point.date);
                }}
              >
                <CartesianGrid vertical={false} stroke="var(--line)" />
                {usual && (
                  <ReferenceArea y1={usual.low} y2={usual.high} fill="#4b10b4" fillOpacity={0.09} />
                )}
                <XAxis
                  dataKey="date"
                  tickFormatter={shortDate}
                  minTickGap={40}
                  tickLine={false}
                  axisLine={false}
                />
                <YAxis
                  width={52}
                  tickLine={false}
                  axisLine={false}
                  domain={[ticks[0] ?? 0, ticks[ticks.length - 1] ?? 1]}
                  ticks={ticks}
                  tickFormatter={(v: number) => signal.format(v).split(' ')[0] ?? ''}
                />
                <Tooltip
                  labelFormatter={(date) => dayTitle(String(date))}
                  formatter={(value) => [signal.format(Number(value)), signal.label]}
                />
                <Area
                  dataKey="value"
                  type="linear"
                  connectNulls
                  stroke="var(--blue)"
                  strokeWidth={2.5}
                  fill="none"
                  dot={{ r: 3.5, fill: 'var(--blue)', strokeWidth: 0 }}
                  activeDot={{ r: 6 }}
                  isAnimationActive={false}
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
          <p className="muted">
            {usual && 'The shaded band is your usual range. '}Click a day to open it.
          </p>
        </>
      )}
      {days && shown.length > 0 && (
        <table className={styles.table}>
          <thead>
            <tr>
              <th>Day</th>
              <th>{signal.label}</th>
              <th>Against usual</th>
              <th>Active time</th>
              <th>Breaks</th>
            </tr>
          </thead>
          <tbody>
            {shown.toReversed().map((day) => {
              const value = day.signals[signal.key];
              const difference = day.enough_data ? changeOf(days, day, signal) : null;
              return (
                <tr key={day.date} onClick={() => open(day.date)}>
                  <td>
                    <a
                      href={`/today?day=${day.date}`}
                      onClick={(event) => {
                        event.preventDefault();
                        event.stopPropagation();
                        open(day.date);
                      }}
                    >
                      {dayTitle(day.date)}
                    </a>
                  </td>
                  <td>
                    {!day.enough_data
                      ? 'Not enough data'
                      : value === null
                        ? 'Not collected'
                        : signal.format(value)}
                  </td>
                  <td data-unusual={difference !== null && difference.distance > 1}>
                    {difference ? percent(difference.share) : ''}
                  </td>
                  <td>{duration(day.active_min)}</td>
                  <td>{day.break_lengths_min.length}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      )}
    </div>
  );
}
