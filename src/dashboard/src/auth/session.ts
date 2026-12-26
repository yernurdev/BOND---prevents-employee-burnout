import { create } from 'zustand';
import { createJSONStorage, persist } from 'zustand/middleware';
import { ApiError, request } from '../api/client';
import { queryClient } from '../api/queryClient';

export type Role = 'employee' | 'manager' | 'hr_admin';

export interface User {
  user_id: string;
  email: string;
  role: Role;
}

interface Session {
  token: string | null;
  user: User | null;
  expired: boolean;
}

// the refresh token is an httpOnly cookie, so scripts never see it
export const useSession = create<Session>()(
  persist((): Session => ({ token: null, user: null, expired: false }), {
    name: 'bond-session',
    storage: createJSONStorage(() => sessionStorage),
  }),
);

const SIGNED_OUT = 'bond-signed-out';

// sign out in one tab = sign out in all of them
window.addEventListener('storage', (event) => {
  if (event.key === SIGNED_OUT) forget();
});

export async function signIn(email: string, password: string): Promise<void> {
  const { access_token: token } = await request<{ access_token: string }>('/auth/login', {
    method: 'POST',
    body: { email, password, remember: true },
  });
  await start(token);
}

async function start(token: string): Promise<void> {
  const user = await request<User>('/me', { token });
  if (useSession.getState().user?.user_id !== user.user_id) queryClient.clear();
  useSession.setState({ token, user, expired: false });
}

export function signOut(): void {
  localStorage.setItem(SIGNED_OUT, String(Date.now()));
  // without a connection the cookie stays, but there is nothing better to do
  void request('/auth/logout', { method: 'POST' }).catch(() => undefined);
  forget();
}

function forget(expired = false): void {
  queryClient.clear();
  useSession.setState({ token: null, user: null, expired });
}

let refreshing: Promise<string> | null = null;

/** Many requests can fail at once, all of them wait for the same new token. */
function newToken(): Promise<string> {
  refreshing ??= request<{ access_token: string }>('/auth/refresh', { method: 'POST' })
    .then((answer) => answer.access_token)
    .finally(() => {
      refreshing = null;
    });
  return refreshing;
}

/** A new tab has no token yet, but the cookie may still be good. */
export async function restoreSession(): Promise<void> {
  if (useSession.getState().user) return;
  try {
    await start(await newToken());
  } catch {
    // not signed in
  }
}

const isUnauthorized = (error: unknown) => error instanceof ApiError && error.status === 401;

export async function authorizedRequest<T>(
  path: string,
  method = 'GET',
  body?: unknown,
): Promise<T> {
  const { token, user } = useSession.getState();
  try {
    return await request<T>(path, { method, body, token: token ?? undefined });
  } catch (error) {
    if (!isUnauthorized(error)) throw error;
  }
  let fresh: string;
  try {
    fresh = await newToken();
  } catch (error) {
    if (isUnauthorized(error) && useSession.getState().token === token) forget(true);
    throw error;
  }
  // signed out or changed the account while we were waiting
  if (useSession.getState().user !== user) throw new ApiError(401, 'unauthorized');
  useSession.setState({ token: fresh });
  return request<T>(path, { method, body, token: fresh });
}
