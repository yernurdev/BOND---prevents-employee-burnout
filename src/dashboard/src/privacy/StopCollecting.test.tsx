import { fireEvent, screen } from '@testing-library/react';
import { afterEach, beforeEach, expect, it } from 'vitest';
import { makeDays } from '../test/days';
import { openApp, resetSession, signInAs, stubApi } from '../test/app';

let state = { stopped: false, agent_online: true, agent_collecting: true };

function stub() {
  return stubApi({
    '/me/trend': [200, { days: makeDays() }],
    '/me/windows': [200, { windows: [] }],
    '/me/collection': () => [200, state],
  });
}

beforeEach(() => {
  signInAs('employee');
  state = { stopped: false, agent_online: true, agent_collecting: true };
});
afterEach(resetSession);

it('stops with one button and waits for the computer (FR-34)', async () => {
  const fetch = stub();
  openApp('/privacy');
  expect(await screen.findByText('BOND is collecting on your computer now.')).toBeVisible();
  state = { ...state, stopped: true };
  fireEvent.click(screen.getByRole('button', { name: 'Stop collecting' }));
  expect(await screen.findByText('Stopping on your computer')).toBeVisible();
  const put = fetch.mock.calls.find(([, init]) => init.method === 'PUT');
  expect(put?.[1].body).toBe('{"stopped":true}');
  state = { ...state, agent_collecting: false };
  expect(await screen.findByText(/^Stopped\. BOND does not listen/)).toBeVisible();
  expect(screen.getByRole('button', { name: 'Start again' })).toBeEnabled();
});

it('shows how to start the agent when it does not run', async () => {
  state = { stopped: false, agent_online: false, agent_collecting: false };
  stub();
  openApp('/privacy');
  expect(await screen.findByText('BOND is not connected from your computer.')).toBeVisible();
  expect(screen.getByText('python -m bond_agent')).toBeVisible();
});

it('reminds on My day that collecting is stopped', async () => {
  state = { stopped: true, agent_online: true, agent_collecting: false };
  stub();
  openApp('/today');
  const start = await screen.findByRole('button', { name: 'Start again' });
  state = { ...state, stopped: false };
  fireEvent.click(start);
  await expect.poll(() => screen.queryByText(/Collecting is stopped/)).toBeNull();
});
