import { NextResponse } from "next/server";
import { checkDatabaseHealth } from "@/lib/db";
export const dynamic = "force-dynamic";
export async function GET() {
  const db = await checkDatabaseHealth();
  return NextResponse.json(
    { dashboard: "online", backend: db.ok ? "online" : "degraded", database: db.detail, engine: "not_connected", mt5: "not_connected", tradingPermission: "disabled" },
    { status: db.ok ? 200 : 503 },
  );
}
