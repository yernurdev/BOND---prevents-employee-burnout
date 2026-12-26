import { Button } from 'antd';
import { NavLink, Outlet } from 'react-router-dom';
import { TEAM_ROLES } from '../auth/roles';
import { signOut, useSession } from '../auth/session';
import styles from './AppLayout.module.css';

export function AppLayout() {
  const user = useSession((session) => session.user);
  if (!user) return null;
  return (
    <>
      <header className={styles.nav}>
        <img className={styles.logo} src="/bond-logo.png" alt="BOND" />
        <nav className={styles.links}>
          <NavLink to="/today">My day</NavLink>
          {TEAM_ROLES.includes(user.role) && <NavLink to="/team">Team</NavLink>}
        </nav>
        <div className={styles.account}>
          <span className={styles.email}>{user.email}</span>
          <Button onClick={() => signOut()}>Sign out</Button>
        </div>
      </header>
      <main className={styles.main}>
        <Outlet />
      </main>
    </>
  );
}
