import { Navigate, Outlet, useLocation } from 'react-router-dom';
import { type Role, useSession } from './session';

// only hides pages, the real check is on the backend
export function RequireAuth({ roles }: { roles?: Role[] }) {
  const user = useSession((session) => session.user);
  const location = useLocation();
  if (!user)
    return <Navigate to="/login" replace state={{ from: location.pathname + location.search }} />;
  if (roles && !roles.includes(user.role)) return <Navigate to="/" replace />;
  return <Outlet />;
}
