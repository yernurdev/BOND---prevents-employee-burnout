import { fireEvent, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it } from 'vitest';
import { authorizedRequest, useSession } from './auth/session';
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
    openApp('/team');
    fillAndSubmit('right');
    await waitFor(async () => expect(await title()).toBe('Team overview'));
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
    stubApi({ '/x': [401, { error: 'unauthorized' }] });
    openApp('/today');
    await expect(authorizedRequest('/x')).rejects.toThrow('401');
    expect(await screen.findByText(/session has ended/)).toBeVisible();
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
    expect(await title()).toBe('Nothing recorded today yet');
    expect(screen.queryByRole('link', { name: 'Team' })).toBeNull();
  });

  it.each(['manager', 'hr_admin'] as const)('shows the team page to %s', async (role) => {
    signInAs(role);
    openApp('/team');
    expect(await title()).toBe('Team overview');
  });

  it('shows a page for a wrong address', async () => {
    signInAs('employee');
    openApp('/nothing');
    expect(await title()).toBe('Page not found');
  });
});
