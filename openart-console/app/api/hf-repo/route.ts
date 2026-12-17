import { NextResponse } from "next/server";
import { MAX_FILE_BYTES, QueryError, repoFileUrl, repoTreeUrl } from "@/lib/hf";

// Reads the DTAP corpus repository (stored as plain directories) so tasks can
// be previewed file by file. Only the DTAP dataset and text files are allowed.
export const runtime = "nodejs";

const CACHE = "public, max-age=300, s-maxage=86400, stale-while-revalidate=604800";

export async function GET(req: Request) {
  const sp = new URL(req.url).searchParams;
  const op = sp.get("op");
  const path = sp.get("path") ?? "";
  let url: string;
  try {
    if (op === "tree") url = repoTreeUrl("dtap", path);
    else if (op === "file") url = repoFileUrl("dtap", path);
    else throw new QueryError("op must be tree or file");
  } catch (err) {
    return NextResponse.json({ error: err instanceof QueryError ? err.message : "bad request" }, { status: 400 });
  }
  try {
    const res = await fetch(url, { headers: { "User-Agent": "openart-console" }, signal: AbortSignal.timeout(20_000), next: { revalidate: 86400 } });
    if (!res.ok) return NextResponse.json({ error: res.status === 404 ? "not found" : `Hugging Face returned ${res.status}` }, { status: res.status === 404 ? 404 : 502 });
    if (op === "tree") {
      const items = (await res.json()) as { type: string; path: string; size?: number }[];
      const files = items.filter((i) => i.type === "file").map((i) => ({ path: i.path, size: i.size ?? 0 }));
      return NextResponse.json({ files }, { headers: { "Cache-Control": CACHE } });
    }
    const declared = Number(res.headers.get("content-length") ?? "0");
    if (declared > MAX_FILE_BYTES * 4) return NextResponse.json({ error: "file too large to preview" }, { status: 413 });
    const buf = new Uint8Array(await res.arrayBuffer());
    const truncated = buf.byteLength > MAX_FILE_BYTES;
    const text = new TextDecoder("utf-8", { fatal: false }).decode(buf.subarray(0, MAX_FILE_BYTES));
    return NextResponse.json({ path, text, truncated }, { headers: { "Cache-Control": CACHE } });
  } catch {
    return NextResponse.json({ error: "Hugging Face did not answer in time; try again." }, { status: 504 });
  }
}
