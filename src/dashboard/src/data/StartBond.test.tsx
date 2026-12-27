import { fireEvent, screen } from '@testing-library/react';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { makeDays } from '../test/days';
import { openApp, resetSession, signInAs, stubApi } from '../test/app';

const OFF = { stopped: false, agent_online: false, agent_collecting: false };

function stub(days = makeDays(), state = OFF) {
  stubApi({
    '/me/trend': [200, { days }],
    '/me/windows': [200, { windows: [] }],
    '/me/collection': () => [200, state],
  });
}

function useSystem(name: string) {
  vi.spyOn(navigator, 'userAgent', 'get').mockReturnValue(name);
}

beforeEach(() => {
  signInAs('employee');
  useSystem('Mozilla/5.0 (Windows NT 10.0; Win64; x64)');
});
afterEach(() => {
  vi.restoreAllMocks();
  resetSession();
});

it.each(['/today', '/privacy'])('starts the agent from %s', async (path) => {
  stub();
  openApp(path);
  const start = await screen.findByRole('link', { name: 'Start BOND' });
  expect(start).toHaveAttribute('href', 'bond://start');
  start.addEventListener('click', (event) => event.preventDefault());
  fireEvent.click(start);
  expect(await screen.findByText(/Did nothing open\?/)).toBeVisible();
});

it('has one button on the first day', async () => {
  stub([]);
  openApp('/today');
  expect(await screen.findAllByRole('link', { name: 'Start BOND' })).toHaveLength(1);
});

it.each([
  { ...OFF, agent_online: true, agent_collecting: true },
  { ...OFF, stopped: true },
])('has no button when there is nothing to start: %o', async (state) => {
  stub(makeDays(), state);
  openApp('/privacy');
  await screen.findByRole('button', { name: /Stop collecting|Start again/ });
  expect(screen.queryByRole('link', { name: 'Start BOND' })).toBeNull();
});

it('shows the double click on other systems', async () => {
  useSystem('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)');
  stub();
  openApp('/privacy');
  expect(await screen.findByText(/in the BOND folder on your computer/)).toBeVisible();
  expect(screen.queryByRole('link', { name: 'Start BOND' })).toBeNull();
});
