import { Card, StatusPill, Unavailable } from "@/components/ui";

export default function DashboardPage() {
  return (
    <div className="space-y-6">
      <h1 className="text-xl font-semibold">Overview</h1>
      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3" aria-label="System status">
        <StatusPill label="Dashboard" value="Online" tone="ok" />
        <StatusPill label="Backend" value="Online" tone="ok" />
        <StatusPill label="Engine" value="Not Connected" tone="off" />
        <StatusPill label="MT5 connection" value="Not Connected" tone="off" />
        <StatusPill label="Account validation" value="Not Connected" tone="off" />
        <StatusPill label="Trading permission" value="Disabled" tone="warn" />
      </div>
      <div className="grid gap-6 lg:grid-cols-2">
        <Card title="Account overview">
          <div className="space-y-2">
            <Unavailable label="Balance" /><Unavailable label="Equity" />
            <Unavailable label="Margin" /><Unavailable label="Free margin" />
          </div>
        </Card>
        <Card title="XAUUSD market monitoring">
          <div className="space-y-2">
            <Unavailable label="Bid" /><Unavailable label="Ask" /><Unavailable label="Spread" />
            <p className="text-xs text-[var(--color-muted)]">Prices appear only from actual broker data once the engine is connected (Stage 6).</p>
          </div>
        </Card>
        <Card title="Bot controls">
          <div className="flex flex-wrap gap-2">
            {["Start", "Stop", "Pause", "Resume"].map((label) => (
              <button key={label} disabled aria-disabled="true"
                className="cursor-not-allowed rounded-lg border border-[var(--color-line)] px-4 py-2 text-sm opacity-50">
                {label}
              </button>
            ))}
          </div>
          <p className="mt-3 text-xs text-[var(--color-muted)]">Not yet implemented — controls arrive in Stage 7, safe monitoring mode only.</p>
        </Card>
        <Card title="Risk status">
          <Unavailable label="Risk engine" />
          <p className="mt-2 text-xs text-[var(--color-muted)]">Risk limits are not configured yet; trading permission is disabled.</p>
        </Card>
      </div>
      <Card title="Recent activity">
        <p className="text-sm text-[var(--color-muted)]">No activity yet. Engine events will appear here after Stage 3–4.</p>
      </Card>
    </div>
  );
}
