import { fireEvent, screen, waitFor } from '@testing-library/react';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { makeDays, makeWindow } from '../test/days';
import { openApp, resetSession, signInAs, stubApi } from '../test/app';
import { toCsv } from './exportData';

beforeEach(() => signInAs('employee'));
afterEach(() => {
  resetSession();
  vi.restoreAllMocks();
});

const windows = [makeWindow('09:00'), makeWindow('09:05')];

it('writes a CSV with empty cells for signals that are not collected', () => {
  const [head, row] = toCsv(windows.map((w) => ({ date: '2026-12-28', ...w }))).split('\r\n');
  expect(head?.split(',')).toHaveLength(11);
  expect(row?.split(',')).toHaveLength(11);
  expect(row).toMatch(/^2026-12-28,.*,37,,/);
});

it('downloads every record (FR-36)', async () => {
  let file: Blob | undefined;
  URL.createObjectURL = (blob) => {
    file = blob as Blob;
    return 'blob:x';
  };
  URL.revokeObjectURL = () => undefined;
  vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => undefined);
  stubApi({ '/me/trend': [200, { days: makeDays() }], '/me/windows': [200, { windows }] });
  openApp('/privacy');
  fireEvent.click(await screen.findByRole('button', { name: 'Download CSV' }));
  expect(await screen.findByText('Downloaded 14 records.')).toBeVisible();
  expect(file?.type).toBe('text/csv');
});

it('shows the last record', async () => {
  stubApi({ '/me/trend': [200, { days: makeDays() }], '/me/windows': [200, { windows }] });
  openApp('/privacy');
  fireEvent.click(await screen.findByRole('button', { name: 'Show record' }));
  expect(screen.getByText(/"active_seconds": 200/)).toBeVisible();
});

it('deletes everything only after a yes (FR-33)', async () => {
  let days = makeDays();
  const fetch = stubApi({
    '/me/trend': () => [200, { days }],
    '/me/windows': [200, { windows: [] }],
    '/me/data': () => {
      days = [];
      return [200, {}];
    },
  });
  const deleted = () => fetch.mock.calls.some(([, init]) => init.method === 'DELETE');
  openApp('/privacy');
  const button = await screen.findByRole('button', { name: 'Delete my data' });
  await waitFor(() => expect(button).toBeEnabled());
  fireEvent.click(button);
  const yes = await screen.findByRole('button', { name: 'Delete all' });
  expect(deleted()).toBe(false);
  fireEvent.click(yes);
  expect(await screen.findByText('There is nothing to delete.')).toBeVisible();
  expect(deleted()).toBe(true);
});
