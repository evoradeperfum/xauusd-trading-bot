import { betterAuth } from "better-auth";
import { drizzleAdapter } from "better-auth/adapters/drizzle";
import { getDb } from "@/lib/db";
import { schema } from "@/lib/db/schema";
import { env } from "@/lib/env";

/**
 * Better Auth configuration (Stage 2).
 * Password hashing, session cookies (HttpOnly, SameSite=Lax, Secure in
 * production), CSRF origin checks and auth rate limiting are provided by
 * the library; no custom password hashing is implemented.
 *
 * Email delivery is NOT configured in Stage 2: password-reset links are
 * logged server-side in development only and never claimed as delivered.
 */
export const auth = betterAuth({
  database: drizzleAdapter(getDb(), { provider: "pg", schema }),
  secret: env().BETTER_AUTH_SECRET,
  baseURL: env().BETTER_AUTH_URL,
  emailAndPassword: {
    enabled: true,
    minPasswordLength: 12,
    requireEmailVerification: false,
    sendResetPassword: async ({ user, url }) => {
      if (env().NODE_ENV === "production") {
        // No email provider configured yet — do not pretend delivery works.
        console.warn("Password reset requested but no email provider is configured.");
        return;
      }
      console.info(`[dev only] Password reset link for ${user.email}: ${url}`);
    },
  },
  session: {
    expiresIn: 60 * 60 * 24 * 7, // 7 days
    updateAge: 60 * 60 * 24, // refresh at most daily
    cookieCache: { enabled: false },
  },
  rateLimit: {
    enabled: true,
    window: 60,
    max: 20,
    customRules: {
      "/sign-in/email": { window: 60, max: 5 },
      "/sign-up/email": { window: 60, max: 5 },
      "/request-password-reset": { window: 60, max: 3 },
    },
  },
  advanced: {
    useSecureCookies: env().NODE_ENV === "production",
    defaultCookieAttributes: { httpOnly: true, sameSite: "lax", path: "/" },
  },
});

export type Session = typeof auth.$Infer.Session;
