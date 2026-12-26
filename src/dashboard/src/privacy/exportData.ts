import { type DayWindow, getDays, getWindows } from '../data/api';

const KEPT_DAYS = 90;

export function toCsv(rows: ({ date: string } & DayWindow)[]): string {
  const first = rows[0];
  if (!first) return '';
  const names = Object.keys(first) as (keyof typeof first)[];
  return [names.join(), ...rows.map((row) => names.map((name) => row[name] ?? '').join())].join(
    '\r\n',
  );
}

/** Everything the server has about this person, as a file (FR-36). */
export async function downloadData(format: 'csv' | 'json', today: string): Promise<number> {
  const days = await getDays(today, KEPT_DAYS);
  const windows: ({ date: string } & DayWindow)[] = [];
  for (const { date } of days) {
    windows.push(...(await getWindows(date)).map((window) => ({ date, ...window })));
  }
  if (windows.length === 0) return 0;
  const text = format === 'csv' ? toCsv(windows) : JSON.stringify({ days, windows }, null, 2);
  const url = URL.createObjectURL(
    new Blob([text], { type: format === 'csv' ? 'text/csv' : 'application/json' }),
  );
  const link = document.createElement('a');
  link.href = url;
  link.download = `bond-${today}.${format}`;
  link.click();
  URL.revokeObjectURL(url);
  return windows.length;
}
