import { fireEvent, screen } from '@testing-library/react';
import { afterEach, describe, expect, it } from 'vitest';
import { authorizedRequest, restoreSession, useSession } from './auth/session';
import { openApp, resetSession, signInAs, stubApi } from './test/app';

const USER = { user_id: 'u_8f3a2b1c9d0e', email: 'manager@bond.test', role: 'manager' };

afterEach(resetSession);

async function title() {
  return (await screen.findByRole('heading', { level: 1 })).textContent;
}

function fillAndSubmit(password: string) {
  fireEvent.change(screen.getByLabelText('E-mail'), { target: { value: USER.email } });
  fireEvent.change(screen.getByLabelText('Password'), { target: { value: password } });
  fireEvent.click(screen.getByRole('button', { name: 'Sign in' }));
}

describe('login', () => {
  it('opens the login page first and then the page that was asked for', async () => {
    const fetch = stubApi({
      '/auth/login': [200, { access_token: 't1' }],
      '/me': [200, USER],
    });
    openApp('/trend');
    fillAndSubmit('right');
    await screen.findByRole('heading', { level: 1, name: 'Trend' });
    expect(fetch.mock.calls[1]?.[1].headers).toEqual({ Authorization: 'Bearer t1' });
    expect(sessionStorage.getItem('bond-session')).not.toContain('right');
  });

  it.each([
    [401, 'Wrong e-mail or password.'],
    [503, 'Something went wrong on the server. Try again in a minute.'],
  ])('explains the answer %i', async (status, text) => {
    stubApi({ '/auth/login': [status, { error: 'x' }] });
    openApp('/');
    fillAndSubmit('wrong');
    expect(await screen.findByText(text)).toBeVisible();
    expect(useSession.getState().token).toBeNull();
  });

  it('returns to the login page when the token has run out', async () => {
    signInAs('employee');
    stubApi({ '/x': [401, {}], '/auth/refresh': [401, {}] });
    openApp('/today');
    await expect(authorizedRequest('/x')).rejects.toThrow('401');
    expect(await screen.findByText(/session has ended/)).toBeVisible();
  });

  it('gets a new token when the old one has run out', async () => {
    signInAs('employee');
    let calls = 0;
    const fetch = stubApi({
      '/x': () => (++calls <= 2 ? [401, {}] : [200, { ok: true }]),
      '/auth/refresh': [200, { access_token: 't2' }],
    });
    const both = await Promise.all([authorizedRequest('/x'), authorizedRequest('/x')]);
    expect(both).toEqual([{ ok: true }, { ok: true }]);
    expect(fetch.mock.calls.filter(([url]) => url.endsWith('/auth/refresh'))).toHaveLength(1);
    expect(useSession.getState().token).toBe('t2');
  });

  it('keeps the user when the server is down during the refresh', async () => {
    signInAs('employee');
    stubApi({ '/x': [401, {}], '/auth/refresh': [503, {}] });
    await expect(authorizedRequest('/x')).rejects.toThrow('503');
    expect(useSession.getState().user).not.toBeNull();
  });

  it('signs in a new tab from the cookie', async () => {
    stubApi({ '/auth/refresh': [200, { access_token: 't3' }], '/me': [200, USER] });
    await restoreSession();
    expect(useSession.getState()).toMatchObject({ token: 't3', user: USER });
  });

  it('signs out in every tab', () => {
    signInAs('employee');
    window.dispatchEvent(new StorageEvent('storage', { key: 'bond-signed-out' }));
    expect(useSession.getState().user).toBeNull();
  });

  it('signs out', async () => {
    signInAs('employee');
    openApp('/today');
    fireEvent.click(screen.getByRole('button', { name: /^Account/ }));
    fireEvent.click(await screen.findByText('Sign out'));
    expect(await screen.findByRole('button', { name: 'Sign in' })).toBeVisible();
    expect(sessionStorage.getItem('bond-session')).not.toContain('employee@bond.test');
  });
});

describe('pages by role', () => {
  it('does not show the team page to an employee', async () => {
    signInAs('employee');
    stubApi({ '/me/trend': [200, { days: [] }] });
    openApp('/team');
    expect(await title()).toBe('Welcome to BOND');
    expect(screen.queryByRole('link', { name: 'Team' })).toBeNull();
  });

  it.each(['manager', 'hr_admin'] as const)('opens the team page first for %s', async (role) => {
    signInAs(role);
    stubApi({ '/team/trend': [200, { name: 'Test team', members: 6, min_people: 5, days: [] }] });
    openApp('/');
    expect(await title()).toBe('No team data yet');
  });

  it('starts a manager on the team page after somebody else signed out', async () => {
    stubApi({
      '/auth/login': [200, { access_token: 't1' }],
      '/me': [200, USER],
      '/team/trend': [200, { name: 'Test team', members: 6, min_people: 5, days: [] }],
    });
    openApp('/today');
    fillAndSubmit('right');
    await screen.findByRole('heading', { level: 1, name: 'No team data yet' });
  });

  it('shows a page for a wrong address', async () => {
    signInAs('employee');
    openApp('/nothing');
    expect(await title()).toBe('Page not found');
  });
});
