"use client";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useState } from "react";
import { signOut } from "@/lib/auth/client";

const NAV = [
  { href: "/dashboard", label: "Overview" },
  { href: "/dashboard/settings", label: "Settings" },
];
export function Shell({ userName, userEmail, children }: { userName: string; userEmail: string; children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const [open, setOpen] = useState(false);
  async function logout() { await signOut(); router.push("/login"); router.refresh(); }
  const links = (
    <nav aria-label="Dashboard" className="space-y-1">
      {NAV.map((item) => (
        <Link key={item.href} href={item.href} aria-current={pathname === item.href ? "page" : undefined}
          className={`block rounded-lg px-3 py-2 text-sm ${pathname === item.href ? "bg-[var(--color-panel-2)] text-white" : "text-[var(--color-muted)] hover:text-white"}`}>
          {item.label}
        </Link>
      ))}
    </nav>
  );
  return (
    <div className="min-h-screen lg:grid lg:grid-cols-[240px_1fr]">
      <aside className="hidden border-r border-[var(--color-line)] bg-[var(--color-panel)] p-4 lg:block">
        <p className="mb-6 text-lg font-semibold">XAUUSD Bot</p>{links}
      </aside>
      <div className="flex min-w-0 flex-col">
        <header className="flex items-center justify-between border-b border-[var(--color-line)] px-4 py-3">
          <button className="lg:hidden" aria-expanded={open} aria-label="Toggle navigation" onClick={() => setOpen(!open)}>☰</button>
          <span className="text-sm text-[var(--color-muted)]">Trading permission: <strong className="text-amber-300">Disabled</strong></span>
          <div className="flex items-center gap-3 text-sm">
            <span className="hidden sm:block">{userName} <span className="text-[var(--color-muted)]">({userEmail})</span></span>
            <button onClick={logout} className="rounded-lg border border-[var(--color-line)] px-3 py-1.5">Log out</button>
          </div>
        </header>
        {open && <div className="border-b border-[var(--color-line)] p-4 lg:hidden">{links}</div>}
        <main className="mx-auto w-full max-w-6xl flex-1 p-4 sm:p-6">{children}</main>
      </div>
    </div>
  );
}
