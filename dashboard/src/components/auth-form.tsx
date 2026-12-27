"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { signIn, signUp, authClient } from "@/lib/auth/client";
import { loginSchema, registerSchema, forgotPasswordSchema } from "@/lib/validation";

type Mode = "login" | "register" | "forgot";
export function AuthForm({ mode }: { mode: Mode }) {
  const router = useRouter();
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [pending, setPending] = useState(false);

  async function onSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault(); setError(null); setNotice(null); setPending(true);
    const data = Object.fromEntries(new FormData(e.currentTarget));
    try {
      if (mode === "register") {
        const parsed = registerSchema.safeParse(data);
        if (!parsed.success) { setError(parsed.error.issues[0]?.message ?? "Invalid input"); return; }
        const res = await signUp.email(parsed.data);
        if (res.error) { setError(res.error.message ?? "Registration failed"); return; }
        router.push("/dashboard"); router.refresh();
      } else if (mode === "login") {
        const parsed = loginSchema.safeParse(data);
        if (!parsed.success) { setError(parsed.error.issues[0]?.message ?? "Invalid input"); return; }
        const res = await signIn.email(parsed.data);
        if (res.error) { setError(res.error.message ?? "Login failed"); return; }
        router.push("/dashboard"); router.refresh();
      } else {
        const parsed = forgotPasswordSchema.safeParse(data);
        if (!parsed.success) { setError(parsed.error.issues[0]?.message ?? "Invalid input"); return; }
        await authClient.requestPasswordReset({ email: parsed.data.email, redirectTo: "/login" });
        setNotice("If an account exists for that email, a reset link will be issued. Email delivery is not configured in this stage; in development the link is logged server-side.");
      }
    } finally { setPending(false); }
  }

  const title = mode === "login" ? "Log in" : mode === "register" ? "Create account" : "Reset password";
  const input = "w-full rounded-lg border border-[var(--color-line)] bg-[var(--color-panel-2)] px-3 py-2 text-sm";
  return (
    <main className="mx-auto flex min-h-screen w-full max-w-md flex-col justify-center px-4">
      <h1 className="mb-1 text-2xl font-semibold">XAUUSD Bot</h1>
      <p className="mb-6 text-sm text-[var(--color-muted)]">{title} · Trading permission: Disabled</p>
      <form onSubmit={onSubmit} className="space-y-4 rounded-xl border border-[var(--color-line)] bg-[var(--color-panel)] p-6" noValidate>
        {mode === "register" && (<label className="block text-sm">Name<input name="name" required autoComplete="name" className={input} /></label>)}
        <label className="block text-sm">Email<input name="email" type="email" required autoComplete="email" className={input} /></label>
        {mode !== "forgot" && (<label className="block text-sm">Password<input name="password" type="password" required minLength={mode === "register" ? 12 : 1} autoComplete={mode === "register" ? "new-password" : "current-password"} className={input} /></label>)}
        {error && <p role="alert" className="text-sm text-red-400">{error}</p>}
        {notice && <p role="status" className="text-sm text-amber-300">{notice}</p>}
        <button disabled={pending} className="w-full rounded-lg bg-[var(--color-accent)] px-4 py-2 font-medium text-black disabled:opacity-50">
          {pending ? "Please wait…" : title}
        </button>
      </form>
      <nav className="mt-4 flex justify-between text-sm text-[var(--color-muted)]" aria-label="Authentication">
        {mode !== "login" && <Link href="/login">Log in</Link>}
        {mode !== "register" && <Link href="/register">Register</Link>}
        {mode !== "forgot" && <Link href="/forgot-password">Forgot password</Link>}
      </nav>
    </main>
  );
}
