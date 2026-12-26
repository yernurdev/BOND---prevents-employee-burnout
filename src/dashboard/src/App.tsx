import { Navigate, Route, Routes } from 'react-router-dom';
import { RequireAuth } from './auth/RequireAuth';
import { TEAM_ROLES } from './auth/roles';
import { ConnectPage } from './connect/ConnectPage';
import { AppLayout } from './layout/AppLayout';
import { LoginPage } from './pages/LoginPage';
import { NotFoundPage } from './pages/NotFoundPage';
import { useSession } from './auth/session';
import { PrivacyPage } from './privacy/PrivacyPage';
import { TeamPage } from './team/TeamPage';
import { TodayPage } from './today/TodayPage';
import { TrendPage } from './trend/TrendPage';

function Home() {
  const user = useSession((session) => session.user);
  return <Navigate to={user && TEAM_ROLES.includes(user.role) ? '/team' : '/today'} replace />;
}

export function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route element={<RequireAuth />}>
        <Route element={<AppLayout />}>
          <Route index element={<Home />} />
          <Route path="/today" element={<TodayPage />} />
          <Route path="/trend" element={<TrendPage />} />
          <Route path="/privacy" element={<PrivacyPage />} />
          <Route path="/connect" element={<ConnectPage />} />
          <Route element={<RequireAuth roles={TEAM_ROLES} />}>
            <Route path="/team" element={<TeamPage />} />
          </Route>
          <Route path="*" element={<NotFoundPage />} />
        </Route>
      </Route>
    </Routes>
  );
}
