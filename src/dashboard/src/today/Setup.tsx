import { useCollection } from '../data/collection';
import { canStart, StartBond } from '../data/StartBond';
import styles from './Setup.module.css';

export function Setup() {
  const { data: state } = useCollection();

  if (state?.agent_online && state.agent_collecting) {
    return (
      <section className={styles.setup}>
        <h2>Your computer is connected</h2>
        <p className="muted" role="status">
          Work as usual. The first numbers appear here in about 5 minutes, without a reload.
        </p>
      </section>
    );
  }
  return (
    <section className={styles.setup}>
      <h2>Connect your computer</h2>
      <p className="muted">BOND gets its numbers from a small program on your computer.</p>
      <ol>
        <li>
          {canStart() ? (
            <StartBond />
          ) : (
            <>
              Open <b>Start BOND</b> in the BOND folder with a double click.
            </>
          )}
        </li>
        <li>
          A page opens in your browser. Read what is collected and press <b>Agree and start</b>.
        </li>
        <li>Work as usual. The first numbers appear here in about 5 minutes, without a reload.</li>
      </ol>
    </section>
  );
}
