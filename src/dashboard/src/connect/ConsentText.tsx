// same number as in src/agent/bond_agent/consent.py. Change the text = bump both
export const CONSENT_VERSION = 4;

/** What a person agrees to (FR-31). */
export function ConsentText({ className }: { className?: string }) {
  return (
    <div className={className}>
      <section>
        <h2>Collected, as a summary of every 5 minutes</h2>
        <ul>
          <li>Typing rhythm: speed, time between keys, share of corrections</li>
          <li>Mouse: speed, number of movements and turns</li>
          <li>How often you change the active window, but not which one</li>
          <li>Active time, work sessions and breaks</li>
          <li>If BOND is running, so this site can show it</li>
        </ul>
      </section>
      <section>
        <h2>Never collected</h2>
        <ul>
          <li>What you type, which keys you press, passwords</li>
          <li>Screenshots, window titles, web addresses, files</li>
        </ul>
      </section>
      <section>
        <h2>Who can see it</h2>
        <ul>
          <li>You see everything. The server keeps it under an ID instead of your name</li>
          <li>
            Your team lead and HR see only numbers of the whole team, and only for 5 or more people
          </li>
        </ul>
      </section>
      <section>
        <h2>You stay in control</h2>
        <ul>
          <li>Stop at any time with one button on the page Your data</li>
          <li>What was already sent stays on the server until you delete it there</li>
          <li>
            The numbers are computed by an algorithm. They say nothing about your health, and no
            decision about you is made from them automatically
          </li>
        </ul>
      </section>
    </div>
  );
}
