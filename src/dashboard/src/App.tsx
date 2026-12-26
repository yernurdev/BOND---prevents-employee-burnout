import { Navigate, Route, Routes } from 'react-router-dom';
import { RequireAuth } from './auth/RequireAuth';
import { TEAM_ROLES } from './auth/roles';
import { AppLayout } from './layout/AppLayout';
import { LoginPage } from './pages/LoginPage';
import { NotFoundPage } from './pages/NotFoundPage';
import { TeamPage } from './pages/TeamPage';
import { PrivacyPage } from './privacy/PrivacyPage';
import { TodayPage } from './today/TodayPage';
import { TrendPage } from './trend/TrendPage';

export function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route element={<RequireAuth />}>
        <Route element={<AppLayout />}>
          <Route index element={<Navigate to="/today" replace />} />
          <Route path="/today" element={<TodayPage />} />
          <Route path="/trend" element={<TrendPage />} />
          <Route path="/privacy" element={<PrivacyPage />} />
          <Route element={<RequireAuth roles={TEAM_ROLES} />}>
            <Route path="/team" element={<TeamPage />} />
          </Route>
          <Route path="*" element={<NotFoundPage />} />
        </Route>
      </Route>
    </Routes>
  );
}
