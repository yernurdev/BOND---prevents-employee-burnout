import { Button } from 'antd';
import { useState } from 'react';
import { useSession } from '../auth/session';
import { useCollection } from './collection';

/** The link is registered by the agent, only on Windows for now (src/agent/README.md). */
export const canStart = () => navigator.userAgent.includes('Windows');

/** A page cannot see if the link worked, so the way without it is always there. */
export function StartBond() {
  const [pressed, setPressed] = useState(false);
  useCollection(pressed);
  // the agent compares it with its own account and asks for consent if it is another one
  const user = useSession((session) => session.user?.user_id);

  if (!canStart()) {
    return (
      <p className="muted">
        To start it, open <b>Start BOND</b> in the BOND folder on your computer.
      </p>
    );
  }
  return (
    <div>
      <Button type="primary" href={`bond://start?user=${user}`} onClick={() => setPressed(true)}>
        Start BOND
      </Button>
      <p className="muted" role="status">
        {pressed
          ? 'Allow the browser to open BOND. If this computer is not connected to your account yet, a page with the button Agree and start opens. Did nothing open? Double click Start BOND in the BOND folder.'
          : 'Or double click Start BOND in the BOND folder.'}
      </p>
    </div>
  );
}
