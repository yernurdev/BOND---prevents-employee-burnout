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
  /** True after the token ran out, so the login page can say why it is shown. */
  expired: boolean;
}

/**
 * Kept in sessionStorage: a reload does not sign the user out, closing the tab does.
 * The token lives 15 minutes and the backend has no refresh token yet.
 */
export const useSession = create<Session>()(
  persist((): Session => ({ token: null, user: null, expired: false }), {
    name: 'bond-session',
    storage: createJSONStorage(() => sessionStorage),
  }),
);

export async function signIn(email: string, password: string): Promise<void> {
  const { access_token: token } = await request<{ access_token: string }>('/auth/login', {
    method: 'POST',
    body: { email, password },
  });
  const user = await request<User>('/me', { token });
  queryClient.clear(); // nothing of the previous user may stay on the screen
  useSession.setState({ token, user, expired: false });
}

export function signOut(expired = false): void {
  queryClient.clear();
  useSession.setState({ token: null, user: null, expired });
}

/** A request of the signed-in user. When the token has run out, the login page opens. */
export async function authorizedRequest<T>(path: string): Promise<T> {
  const { token } = useSession.getState();
  try {
    return await request<T>(path, { token: token ?? undefined });
  } catch (error) {
    // The user could have signed in again while this request was on its way.
    const isCurrent = useSession.getState().token === token;
    if (error instanceof ApiError && error.status === 401 && isCurrent) signOut(true);
    throw error;
  }
}
