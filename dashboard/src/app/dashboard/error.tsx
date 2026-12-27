"use client";
export default function DashboardError({ reset }: { error: Error; reset: () => void }) {
  return (<div role="alert" className="space-y-3"><p>Something went wrong loading the dashboard.</p>
    <button onClick={reset} className="rounded-lg border border-[var(--color-line)] px-3 py-1.5 text-sm">Retry</button></div>);
}
