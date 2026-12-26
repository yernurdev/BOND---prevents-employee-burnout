import { Button, Typography } from 'antd';
import { type Collection, isChanging, useCollection, useSetStopped } from '../data/collection';
import styles from './PrivacyPage.module.css';

export function StopCollecting() {
  const { data: state, isError } = useCollection();
  const { mutate, isPending } = useSetStopped();

  return (
    <section>
      <h2>Stop collecting</h2>
      {state ? (
        <>
          <p role="status" className={styles.state} data-on={isCollecting(state)}>
            {describe(state)}
          </p>
          <Button loading={isPending} onClick={() => mutate(!state.stopped)}>
            {state.stopped ? 'Start again' : 'Stop collecting'}
          </Button>
          {!state.stopped && !state.agent_online && (
            <p className="muted">
              To start it, run this in the folder src/agent:{' '}
              <Typography.Text code copyable>
                python -m bond_agent
              </Typography.Text>
            </p>
          )}
          {!state.stopped && (
            <p className="muted">
              Records that are not sent yet are deleted from your computer when you stop. What is on
              the server stays until you delete it below.
            </p>
          )}
        </>
      ) : (
        <p className="muted">{isError ? 'The server does not answer.' : 'Loading'}</p>
      )}
    </section>
  );
}

const isCollecting = (state: Collection) => state.agent_online && state.agent_collecting;

function describe(state: Collection): string {
  if (isChanging(state)) return state.stopped ? 'Stopping on your computer' : 'Starting';
  if (state.stopped) {
    return state.agent_online
      ? 'Stopped. BOND does not listen to your keyboard and mouse.'
      : 'Stopped. The server takes no new records. If BOND runs without internet, it stops when the connection is back.';
  }
  return state.agent_online
    ? 'BOND is collecting on your computer now.'
    : 'BOND is not connected from your computer.';
}
