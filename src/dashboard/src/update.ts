const CHECK_EVERY_MS = 5 * 60_000;

const script = (html: string) => /assets\/index-[\w-]+\.js/.exec(html)?.[0];

/** A tab can stay open for weeks. When a new version is out, load it. */
export function watchForUpdates(): void {
  if (import.meta.env.DEV) return;
  const current = script(document.documentElement.innerHTML);
  let last = 0;
  async function check() {
    if (document.hidden || Date.now() - last < 10_000) return;
    last = Date.now();
    try {
      const latest = script(await (await fetch('/', { cache: 'no-store' })).text());
      if (latest && latest !== current && location.pathname !== '/login') location.reload();
    } catch {
      // offline, try next time
    }
  }
  setInterval(() => void check(), CHECK_EVERY_MS);
  window.addEventListener('focus', () => void check());
  document.addEventListener('visibilitychange', () => void check());
}
