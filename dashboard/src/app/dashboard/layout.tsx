import { requireSession } from "@/lib/auth/session";
import { Shell } from "@/components/shell";
export default async function DashboardLayout({ children }: { children: React.ReactNode }) {
  const session = await requireSession();
  return <Shell userName={session.user.name} userEmail={session.user.email}>{children}</Shell>;
}
