import { Button } from 'antd';
import { useState } from 'react';
import { useCollection } from './collection';

/** The link is registered by the agent, only on Windows for now (src/agent/README.md). */
export const canStart = () => navigator.userAgent.includes('Windows');

/** A page cannot see if the link worked, so the way without it is always there. */
export function StartBond() {
  const [pressed, setPressed] = useState(false);
  useCollection(pressed);

  if (!canStart()) {
    return (
      <p className="muted">
        To start it, open <b>Start BOND</b> in the BOND folder on your computer.
      </p>
    );
  }
  return (
    <div>
      <Button type="primary" href="bond://start" onClick={() => setPressed(true)}>
        Start BOND
      </Button>
      <p className="muted" role="status">
        {pressed
          ? 'Allow the browser to open BOND. Did nothing open? Double click Start BOND in the BOND folder.'
          : 'Or double click Start BOND in the BOND folder.'}
      </p>
    </div>
  );
}
