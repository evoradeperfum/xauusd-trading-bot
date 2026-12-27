import { neon } from "@neondatabase/serverless";
import { drizzle } from "drizzle-orm/neon-http";
import { sql } from "drizzle-orm";
import { env } from "@/lib/env";
import { schema } from "./schema";

let db: ReturnType<typeof drizzle<typeof schema>> | undefined;

/** Lazy Neon/Drizzle client (server-only). */
export function getDb() {
  db ??= drizzle(neon(env().DATABASE_URL), { schema });
  return db;
}

export async function checkDatabaseHealth(): Promise<{ ok: boolean; detail: string }> {
  try {
    await getDb().execute(sql`select 1`);
    return { ok: true, detail: "database reachable" };
  } catch (error) {
    return { ok: false, detail: error instanceof Error ? error.message : "unknown error" };
  }
}
