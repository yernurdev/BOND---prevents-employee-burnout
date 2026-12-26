import { Button, Dropdown } from 'antd';
import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom';
import { TEAM_ROLES } from '../auth/roles';
import { signOut, useSession } from '../auth/session';
import { RestBar } from '../rest/RestBar';
import styles from './AppLayout.module.css';

export function AppLayout() {
  const user = useSession((session) => session.user);
  const navigate = useNavigate();
  if (!user) return null;
  return (
    <>
      <header className={styles.nav}>
        <Link to="/today" className={styles.home}>
          <img src="/bond-logo.png" alt="BOND" />
        </Link>
        <nav className={styles.links}>
          <NavLink to="/today">My day</NavLink>
          <NavLink to="/trend">Trend</NavLink>
          <NavLink to="/privacy">Your data</NavLink>
          {TEAM_ROLES.includes(user.role) && <NavLink to="/team">Team</NavLink>}
        </nav>
        <Dropdown
          trigger={['click']}
          placement="bottomRight"
          menu={{
            items: [
              { key: 'email', label: user.email, disabled: true },
              { type: 'divider' },
              { key: 'privacy', label: 'Your data' },
              { key: 'out', label: 'Sign out' },
            ],
            onClick: ({ key }) => {
              if (key === 'out') signOut();
              if (key === 'privacy') void navigate('/privacy');
            },
          }}
        >
          <Button shape="circle" size="large" aria-label={`Account ${user.email}`}>
            {user.email.charAt(0).toUpperCase()}
          </Button>
        </Dropdown>
      </header>
      <main className={styles.main}>
        <Outlet />
      </main>
      <RestBar />
    </>
  );
}
