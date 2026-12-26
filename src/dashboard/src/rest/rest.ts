import { create } from 'zustand';
import { createJSONStorage, persist } from 'zustand/middleware';

/** The break timer goes on when you open another page or reload. */
export const useRest = create<{ until: number | null }>()(
  persist((): { until: number | null } => ({ until: null }), {
    name: 'bond-break',
    storage: createJSONStorage(() => sessionStorage),
  }),
);

export function startRest(minutes: number) {
  useRest.setState({ until: Date.now() + minutes * 60_000 });
}

export function endRest() {
  useRest.setState({ until: null });
}
