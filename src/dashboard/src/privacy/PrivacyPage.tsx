import { App, Button, Typography } from 'antd';
import { queryClient } from '../api/queryClient';
import { authorizedRequest } from '../auth/session';
import { useState } from 'react';
import { useDays, useWindows } from '../data/api';
import { clock, dayTitle, number, toDay } from '../data/format';
import { SIGNALS } from '../data/signals';
import { usePageTitle } from '../usePageTitle';
import { downloadData } from './exportData';
import styles from './PrivacyPage.module.css';

export function PrivacyPage() {
  usePageTitle('Your data');
  const today = toDay(new Date());
  const { data: days } = useDays(today);
  const lastDay = days?.[days.length - 1];
  const { data: windows } = useWindows(lastDay?.date ?? today);
  const lastWindow = windows?.[windows.length - 1];
  const [showRaw, setShowRaw] = useState(false);

  return (
    <div className={styles.page}>
      <header>
        <h1>Your data</h1>
        <p className="muted">Only you see it. Your team lead and HR cannot open these pages.</p>
      </header>

      <div className={styles.columns}>
        <section>
          <h2>What BOND collects</h2>
          <ul className={styles.list}>
            {SIGNALS.map(({ key, label, about }) => (
              <li key={key}>
                <span>
                  <b>{label}</b>
                  <small>{about}</small>
                </span>
                {lastDay && (
                  <em data-on={lastDay.signals[key] !== null}>
                    {lastDay.signals[key] === null ? 'Not collected' : 'Collected'}
                  </em>
                )}
              </li>
            ))}
          </ul>
          <p className={styles.never}>
            Never collected: what you type, which keys you press, screenshots, window titles, web
            addresses, files.
          </p>
        </section>

        <div className={styles.actions}>
          <section>
            <h2>See the last record</h2>
            <p>
              {lastWindow && lastDay
                ? `This is exactly what the server keeps for 5 minutes, ${dayTitle(lastDay.date)} at ${clock(lastWindow.start)}.`
                : 'The server has nothing about you yet.'}
            </p>
            {lastWindow && (
              <Button aria-expanded={showRaw} onClick={() => setShowRaw(!showRaw)}>
                {showRaw ? 'Hide record' : 'Show record'}
              </Button>
            )}
            {showRaw && lastWindow && (
              <pre className={styles.raw}>{JSON.stringify(lastWindow, null, 2)}</pre>
            )}
          </section>

          <Download today={today} />

          <section>
            <h2>Stop collecting</h2>
            <p>
              Run this in the folder src/agent on your computer. Collection stops in about a second.
            </p>
            <Typography.Text code copyable className={styles.command}>
              python -m bond_agent consent --withdraw
            </Typography.Text>
            <p className="muted">
              What is not sent yet is deleted from your computer. To remove the rest, delete it
              below.
            </p>
          </section>

          <Delete hasData={Boolean(days?.length)} />
        </div>
      </div>

      <p className="muted">
        The numbers are computed by an algorithm. No decision about you is made from them
        automatically.
      </p>
    </div>
  );
}

function Delete({ hasData }: { hasData: boolean }) {
  const { modal, message } = App.useApp();

  function ask() {
    modal.confirm({
      title: 'Delete all your data from the server?',
      content:
        'Every day and every record is removed at once. It cannot be undone, and BOND starts learning your usual rhythm again. If the agent is running, it goes on sending new records.',
      okText: 'Delete all',
      okButtonProps: { danger: true },
      autoFocusButton: 'cancel',
      onOk: async () => {
        try {
          await authorizedRequest('/me/data', 'DELETE');
        } catch {
          void message.error('Nothing was deleted: the server does not answer. Try again.');
          return;
        }
        await queryClient.invalidateQueries();
        void message.success('All your data is deleted.');
      },
    });
  }

  return (
    <section>
      <h2>Delete</h2>
      <p>Remove everything the server has about your work. Your account stays.</p>
      <Button danger disabled={!hasData} onClick={ask}>
        Delete my data
      </Button>
      {!hasData && <p className="muted">There is nothing to delete.</p>}
    </section>
  );
}

function Download({ today }: { today: string }) {
  const [busy, setBusy] = useState<'csv' | 'json' | null>(null);
  const [result, setResult] = useState('');

  async function download(format: 'csv' | 'json') {
    setBusy(format);
    setResult('');
    try {
      const count = await downloadData(format, today);
      setResult(
        count ? `Downloaded ${number(count)} records.` : 'There is nothing to download yet.',
      );
    } catch {
      setResult('The download did not work: the server does not answer. Try again.');
    } finally {
      setBusy(null);
    }
  }

  return (
    <section>
      <h2>Download</h2>
      <p>Every 5-minute record of the last 90 days in one file.</p>
      <div className={styles.buttons}>
        <Button
          loading={busy === 'csv'}
          disabled={busy !== null}
          onClick={() => void download('csv')}
        >
          Download CSV
        </Button>
        <Button
          loading={busy === 'json'}
          disabled={busy !== null}
          onClick={() => void download('json')}
        >
          Download JSON
        </Button>
        <span role="status">{result}</span>
      </div>
    </section>
  );
}
