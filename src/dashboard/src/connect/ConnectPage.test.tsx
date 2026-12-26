import { fireEvent, screen } from '@testing-library/react';
import { afterEach, beforeEach, expect, it } from 'vitest';
import { openApp, resetSession, signInAs, stubApi } from '../test/app';
import { CONSENT_VERSION } from './ConsentText';

let state = { stopped: false, agent_online: false, agent_collecting: false };
let approve: [number, unknown] = [200, { status: 'connected' }];

function stub() {
  return stubApi({
    '/me/trend': [200, { days: [] }],
    '/me/windows': [200, { windows: [] }],
    '/me/collection': () => [200, state],
    '/devices/approve': () => approve,
  });
}

beforeEach(() => {
  signInAs('employee');
  state = { stopped: false, agent_online: false, agent_collecting: false };
  approve = [200, { status: 'connected' }];
});
afterEach(resetSession);

const button = () => screen.findByRole('button', { name: 'Agree and start' });

it('shows what is collected before the agreement (FR-31)', async () => {
  const fetch = stub();
  openApp('/connect?code=abc');
  await button();
  for (const title of [/^Collected/, 'Never collected', 'Who can see it']) {
    expect(screen.getByRole('heading', { name: title })).toBeVisible();
  }
  expect(screen.getByText('employee@bond.test')).toBeVisible();
  expect(fetch.mock.calls.some(([url]) => url.includes('/devices/approve'))).toBe(false);
});

it('connects the computer with one button and opens My day', async () => {
  const fetch = stub();
  openApp('/connect?code=abc');
  fireEvent.click(await button());
  expect(await screen.findByText(/^Connecting to your computer/)).toBeVisible();
  const sent = fetch.mock.calls.find(([url]) => url.includes('/devices/approve'));
  expect(JSON.parse(sent?.[1].body as string)).toEqual({
    code: 'abc',
    consent_version: CONSENT_VERSION,
  });
  state = { stopped: false, agent_online: true, agent_collecting: true };
  expect(await screen.findByText('Your computer is connected')).toBeVisible();
});

it.each([
  [404, /too old/],
  [409, /different versions/],
  [503, /does not answer/],
])('explains the error %i', async (status, text) => {
  approve = [status, { error: 'x' }];
  stub();
  openApp('/connect?code=abc');
  fireEvent.click(await button());
  expect(await screen.findByText(text)).toBeVisible();
  expect(await button()).toBeEnabled();
});

it('tells a new user how to start without any commands', async () => {
  stub();
  openApp('/connect');
  expect(await screen.findByText('Start BOND')).toBeVisible();
  expect(document.body.textContent).not.toContain('python');
});
