import { QueryClientProvider } from '@tanstack/react-query';
import { render } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { vi } from 'vitest';
import { queryClient } from '../api/queryClient';
import { App } from '../App';
import { type Role, signOut, useSession } from '../auth/session';

type Answer = [status: number, body: unknown];

export function openApp(path: string) {
  render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[path]}>
        <App />
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

export function signInAs(role: Role) {
  const user = { user_id: 'u_8f3a2b1c9d0e', email: `${role}@bond.test`, role };
  useSession.setState({ token: 'token', user, expired: false });
}

export function resetSession() {
  signOut();
}

export function stubApi(answers: Record<string, Answer | (() => Answer)>) {
  const fetch = vi.fn((url: string, init: RequestInit) => {
    void init;
    const path = url.replace(/^.*\/api\/v1/, '');
    const answer = answers[path] ?? answers[path.replace(/\?.*/, '')] ?? [404, {}];
    const [status, body] = typeof answer === 'function' ? answer() : answer;
    return Promise.resolve(Response.json(body, { status }));
  });
  vi.stubGlobal('fetch', fetch);
  return fetch;
}
