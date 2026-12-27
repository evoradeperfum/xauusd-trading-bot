import { headers } from "next/headers";
import { redirect } from "next/navigation";
import { auth } from "./index";

/** Server-side session validation for protected pages/actions. */
export async function getSession() {
  return auth.api.getSession({ headers: await headers() });
}

export async function requireSession() {
  const session = await getSession();
  if (!session) redirect("/login");
  return session;
}

export function isSessionExpired(expiresAt: Date, now: Date = new Date()): boolean {
  return expiresAt.getTime() <= now.getTime();
}

/** Ownership isolation: a record is accessible only by its owner. */
export function assertOwner(recordUserId: string, sessionUserId: string): void {
  if (recordUserId !== sessionUserId) {
    throw new Error("Forbidden: record does not belong to the authenticated user");
  }
}
