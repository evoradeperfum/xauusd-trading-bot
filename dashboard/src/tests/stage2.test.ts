import { describe, expect, it } from "vitest";
import { readFileSync, readdirSync } from "node:fs";
import path from "node:path";
import { parseEnv } from "@/lib/env";
import { loginSchema, registerSchema, forgotPasswordSchema } from "@/lib/validation";
import { assertOwner, isSessionExpired } from "@/lib/auth/session";

const validEnv = {
  DATABASE_URL: "postgresql://user:pass@host/db?sslmode=require",
  BETTER_AUTH_SECRET: "x".repeat(32),
  BETTER_AUTH_URL: "http://localhost:3000",
};

describe("environment validation", () => {
  it("accepts valid env", () => expect(parseEnv(validEnv).BETTER_AUTH_URL).toContain("localhost"));
  it("rejects missing DATABASE_URL", () =>
    expect(() => parseEnv({ ...validEnv, DATABASE_URL: "" })).toThrow(/DATABASE_URL/));
  it("rejects non-postgres DATABASE_URL", () =>
    expect(() => parseEnv({ ...validEnv, DATABASE_URL: "mysql://x" })).toThrow(/PostgreSQL/));
  it("rejects short auth secret", () =>
    expect(() => parseEnv({ ...validEnv, BETTER_AUTH_SECRET: "short" })).toThrow(/32/));
});

describe("auth input validation", () => {
  it("registration requires name, valid email, 12+ char password", () => {
    expect(registerSchema.safeParse({ name: "A", email: "a@b.co", password: "longenough123" }).success).toBe(true);
    expect(registerSchema.safeParse({ name: "", email: "a@b.co", password: "longenough123" }).success).toBe(false);
    expect(registerSchema.safeParse({ name: "A", email: "nope", password: "longenough123" }).success).toBe(false);
    expect(registerSchema.safeParse({ name: "A", email: "a@b.co", password: "short" }).success).toBe(false);
  });
  it("login validation", () => {
    expect(loginSchema.safeParse({ email: "a@b.co", password: "x" }).success).toBe(true);
    expect(loginSchema.safeParse({ email: "a@b.co", password: "" }).success).toBe(false);
  });
  it("forgot-password validation", () => {
    expect(forgotPasswordSchema.safeParse({ email: "a@b.co" }).success).toBe(true);
    expect(forgotPasswordSchema.safeParse({ email: "bad" }).success).toBe(false);
  });
});

describe("session + ownership", () => {
  it("session expiration", () => {
    const now = new Date("2026-12-27T00:00:00Z");
    expect(isSessionExpired(new Date("2026-12-26T00:00:00Z"), now)).toBe(true);
    expect(isSessionExpired(new Date("2026-12-28T00:00:00Z"), now)).toBe(false);
  });
  it("ownership isolation", () => {
    expect(() => assertOwner("user-1", "user-1")).not.toThrow();
    expect(() => assertOwner("user-1", "user-2")).toThrow(/Forbidden/);
  });
  it("protected layout requires a session (unauthenticated rejection)", () => {
    const layout = readFileSync(path.join(process.cwd(), "src/app/dashboard/layout.tsx"), "utf8");
    expect(layout).toContain("requireSession");
    const sessionLib = readFileSync(path.join(process.cwd(), "src/lib/auth/session.ts"), "utf8");
    expect(sessionLib).toContain('redirect("/login")');
  });
  it("logout is wired in the shell", () => {
    const shell = readFileSync(path.join(process.cwd(), "src/components/shell.tsx"), "utf8");
    expect(shell).toContain("signOut");
  });
});

describe("migrations", () => {
  it("version-controlled migration exists with FKs and no broker password column", () => {
    const dir = path.join(process.cwd(), "drizzle");
    const sqlFiles = readdirSync(dir).filter((f) => f.endsWith(".sql"));
    expect(sqlFiles.length).toBeGreaterThan(0);
    const sql = sqlFiles.map((f) => readFileSync(path.join(dir, f), "utf8")).join("\n");
    expect(sql).toContain('CREATE TABLE "user"');
    expect(sql).toContain('CREATE TABLE "engines"');
    expect(sql).toContain("REFERENCES");
    expect(sql.toLowerCase()).not.toContain("broker_password");
    expect(sql.toLowerCase()).not.toContain("mt5_password");
  });
});

describe("database connectivity", () => {
  it.skipIf(!process.env.TEST_DATABASE_URL)("connects when TEST_DATABASE_URL is set", async () => {
    process.env.DATABASE_URL = process.env.TEST_DATABASE_URL;
    process.env.BETTER_AUTH_SECRET ??= "x".repeat(32);
    const { checkDatabaseHealth } = await import("@/lib/db");
    const health = await checkDatabaseHealth();
    expect(health.ok).toBe(true);
  });
});
