import { NavLink, Outlet } from 'react-router-dom';
import styles from './AppLayout.module.css';

export function AppLayout() {
  return (
    <>
      <header className={styles.nav}>
        <img className={styles.logo} src="/bond-logo.png" alt="BOND" />
        <nav className={styles.links}>
          <NavLink to="/today">My day</NavLink>
          <NavLink to="/team">Team</NavLink>
        </nav>
      </header>
      <main className={styles.main}>
        <Outlet />
      </main>
    </>
  );
}
