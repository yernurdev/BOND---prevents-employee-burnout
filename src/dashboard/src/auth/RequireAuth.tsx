import { Navigate, Outlet, useLocation } from 'react-router-dom';
import { type Role, useSession } from './session';

/**
 * Hides pages from people who should not open them. It is only for convenience:
 * the backend checks the token and the role of every request.
 */
export function RequireAuth({ roles }: { roles?: Role[] }) {
  const user = useSession((session) => session.user);
  const location = useLocation();
  if (!user) return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  if (roles && !roles.includes(user.role)) return <Navigate to="/" replace />;
  return <Outlet />;
}
