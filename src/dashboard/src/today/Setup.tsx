import { Typography } from 'antd';
import styles from './Setup.module.css';

const STEPS = [
  ['Read what is collected and agree', 'python -m bond_agent consent'],
  ['Start the agent and sign in with this account', 'python -m bond_agent'],
] as const;

export function Setup() {
  return (
    <section className={styles.setup}>
      <h2>Connect your computer</h2>
      <p className="muted">
        BOND gets its numbers from a small program on your computer. Run it from the folder
        src/agent.
      </p>
      <ol>
        {STEPS.map(([text, command]) => (
          <li key={command}>
            {text}
            <Typography.Text code copyable>
              {command}
            </Typography.Text>
          </li>
        ))}
        <li>Work as usual. The first numbers appear here in about 5 minutes, without a reload.</li>
      </ol>
    </section>
  );
}
