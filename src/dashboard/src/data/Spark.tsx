/** A tiny line of the last days. Gaps stay gaps. */
export function Spark({ values }: { values: (number | null)[] }) {
  const known = values.filter((v) => v !== null);
  if (known.length < 2) return <svg width="96" height="28" aria-hidden />;
  const low = Math.min(...known);
  const height = Math.max(...known) - low || 1;
  const points = values.flatMap((v, i) =>
    v === null
      ? []
      : [[2 + (i / (values.length - 1)) * 90, 25 - ((v - low) / height) * 22] as const],
  );
  const end = points[points.length - 1];
  return (
    <svg width="96" height="28" aria-hidden>
      <polyline
        points={points.map((p) => p.join()).join(' ')}
        fill="none"
        stroke="#9fb0ff"
        strokeWidth="2"
        strokeLinejoin="round"
      />
      {end && <circle cx={end[0]} cy={end[1]} r="3" fill="var(--blue)" />}
    </svg>
  );
}
