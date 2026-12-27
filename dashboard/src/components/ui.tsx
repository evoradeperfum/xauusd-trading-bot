export function Card({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="rounded-xl border border-[var(--color-line)] bg-[var(--color-panel)] p-5">
      <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-[var(--color-muted)]">{title}</h2>
      {children}
    </section>
  );
}
export function StatusPill({ label, value, tone }: { label: string; value: string; tone: "ok" | "off" | "warn" }) {
  const dot = tone === "ok" ? "bg-emerald-400" : tone === "warn" ? "bg-amber-400" : "bg-slate-500";
  return (
    <div className="flex items-center justify-between rounded-lg bg-[var(--color-panel-2)] px-4 py-3">
      <span className="text-sm text-[var(--color-muted)]">{label}</span>
      <span className="flex items-center gap-2 text-sm font-medium">
        <span aria-hidden className={`h-2 w-2 rounded-full ${dot}`} />{value}
      </span>
    </div>
  );
}
export function Unavailable({ label }: { label: string }) {
  return <p className="text-sm text-[var(--color-muted)]">{label}: <span className="font-medium text-slate-300">Unavailable — engine not connected</span></p>;
}
