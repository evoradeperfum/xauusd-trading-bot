import { requireSession } from "@/lib/auth/session";
import { Card } from "@/components/ui";
export default async function SettingsPage() {
  const session = await requireSession();
  return (
    <div className="space-y-6">
      <h1 className="text-xl font-semibold">Settings</h1>
      <Card title="Profile">
        <dl className="space-y-2 text-sm">
          <div className="flex justify-between"><dt className="text-[var(--color-muted)]">Name</dt><dd>{session.user.name}</dd></div>
          <div className="flex justify-between"><dt className="text-[var(--color-muted)]">Email</dt><dd>{session.user.email}</dd></div>
        </dl>
      </Card>
      <Card title="Engine & account">
        <p className="text-sm text-[var(--color-muted)]">No engine paired yet. Engine pairing and account profiles arrive in Stages 3–5. Trading permission: <strong className="text-amber-300">Disabled</strong>.</p>
      </Card>
    </div>
  );
}
