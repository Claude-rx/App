import { NextResponse } from "next/server";

export const dynamic = "force-dynamic";

export function GET() {
  return NextResponse.json({ ok: true, service: "openart-console", time: new Date().toISOString() }, { headers: { "Cache-Control": "no-store" } });
}
