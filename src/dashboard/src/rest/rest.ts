import { create } from 'zustand';

/** The break timer. It lives here so it keeps going when you open another page. */
export const useRest = create<{ until: number | null }>()(() => ({ until: null }));

export function startRest(minutes: number) {
  useRest.setState({ until: Date.now() + minutes * 60_000 });
}

export function endRest() {
  useRest.setState({ until: null });
}
