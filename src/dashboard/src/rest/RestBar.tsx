import { Button } from 'antd';
import { useEffect, useState } from 'react';
import styles from './RestBar.module.css';
import { endRest, useRest } from './rest';

export function RestBar() {
  const until = useRest((state) => state.until);
  return until === null ? null : <Countdown key={until} until={until} />;
}

function Countdown({ until }: { until: number }) {
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), 500);
    return () => clearInterval(timer);
  }, []);

  const left = Math.max(0, Math.ceil((until - now) / 1000));
  const time = `${Math.floor(left / 60)}:${String(left % 60).padStart(2, '0')}`;
  return (
    <div className={styles.bar} role="status">
      <span>
        {left > 0 ? 'Break. Look away from the screen for a bit.' : 'Your break is over.'}
      </span>
      {left > 0 && (
        <strong className={styles.time} aria-hidden>
          {time}
        </strong>
      )}
      <Button onClick={endRest}>{left > 0 ? 'End break' : 'Back to work'}</Button>
    </div>
  );
}
