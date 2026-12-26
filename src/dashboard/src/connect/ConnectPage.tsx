import { useMutation, useQueryClient } from '@tanstack/react-query';
import { Alert, App, Button } from 'antd';
import { useEffect } from 'react';
import { Navigate, useNavigate, useSearchParams } from 'react-router-dom';
import { ApiError } from '../api/client';
import { authorizedRequest, useSession } from '../auth/session';
import { useCollection } from '../data/collection';
import { usePageTitle } from '../usePageTitle';
import styles from './ConnectPage.module.css';
import { CONSENT_VERSION, ConsentText } from './ConsentText';

/** BOND on the computer opens this page and waits for the button. */
export function ConnectPage() {
  usePageTitle('Connect your computer');
  const code = useSearchParams()[0].get('code');
  const email = useSession((session) => session.user?.email);
  const navigate = useNavigate();
  const client = useQueryClient();
  const { message } = App.useApp();
  const agree = useMutation({
    mutationFn: () =>
      authorizedRequest('/devices/approve', 'POST', { code, consent_version: CONSENT_VERSION }),
    onSuccess: () => client.invalidateQueries({ queryKey: ['collection'] }),
  });
  const { data: state } = useCollection(agree.isSuccess);
  const connected = agree.isSuccess && state?.agent_online && state.agent_collecting;

  useEffect(() => {
    if (!connected) return;
    void message.success('Your computer is connected.');
    void navigate('/today', { replace: true });
  }, [connected, message, navigate]);

  if (!code) return <Navigate to="/today" replace />;

  return (
    <div className={styles.page}>
      <header>
        <h1>Connect your computer</h1>
        <p className="muted">
          BOND compares how you work with your own usual rhythm. Nothing is collected until you
          agree.
        </p>
      </header>
      <ConsentText className={styles.text} />
      <div className={styles.answer}>
        {agree.isError && <Alert type="warning" showIcon title={explain(agree.error)} />}
        {agree.isSuccess ? (
          <p role="status">
            Connecting to your computer. Keep the BOND window open, this takes a few seconds.
          </p>
        ) : (
          <>
            <p>
              Agree only if you have just opened BOND on this computer. It will be connected to{' '}
              <b>{email}</b>.
            </p>
            <div className={styles.buttons}>
              <Button type="primary" loading={agree.isPending} onClick={() => agree.mutate()}>
                Agree and start
              </Button>
              <Button onClick={() => void navigate('/today')}>Not now</Button>
            </div>
          </>
        )}
      </div>
    </div>
  );
}

function explain(error: unknown): string {
  const status = error instanceof ApiError ? error.status : -1;
  if (status === 404) return 'This page is too old. Open Start BOND on your computer again.';
  if (status === 409) {
    return 'BOND on your computer and this site have different versions. Update BOND and open it again.';
  }
  return 'Nothing has changed: the server does not answer. Try again.';
}
