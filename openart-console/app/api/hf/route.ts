import { NextResponse } from "next/server";
import { DATASETS } from "@/lib/catalog";
import { HF_SERVER, LOCAL_QUERY_DATASETS, QueryError, applyLocalQuery, buildUpstreamUrl, parseQuery, type HfQuery, type ViewerRow } from "@/lib/hf";

// Allowlisted proxy to the Hugging Face dataset viewer. Responses are cached
// at the edge so browsing stays fast and well under HF's anonymous rate limits.
export const runtime = "nodejs";

const CACHE = "public, max-age=60, s-maxage=3600, stale-while-revalidate=86400";

export async function GET(req: Request) {
  let upstream: string;
  let query: HfQuery;
  let indexed = false; // /search and /filter need HF's DuckDB index, which unloads when idle
  try {
    query = parseQuery(new URL(req.url).searchParams);
    upstream = buildUpstreamUrl(query);
    indexed = /\/(search|filter)\?/.test(upstream);
  } catch (err) {
    const message = err instanceof QueryError ? err.message : "bad request";
    return NextResponse.json({ error: message }, { status: 400 });
  }
  if (indexed && LOCAL_QUERY_DATASETS.has(query.ds)) {
    try {
      const all = await loadAllRows(query.ds, query.config);
      return NextResponse.json(applyLocalQuery(all, query), { headers: { "Cache-Control": CACHE } });
    } catch (err) {
      if (err instanceof QueryError) return NextResponse.json({ error: err.message }, { status: 400 });
      return NextResponse.json({ error: "Hugging Face did not answer in time; try again." }, { status: 504, headers: { "Cache-Control": "no-store" } });
    }
  }
  try {
    const res = await fetch(upstream, {
      headers: { Accept: "application/json", "User-Agent": "openart-console" },
      signal: AbortSignal.timeout(indexed ? 28_000 : 20_000),
      next: { revalidate: 3600 },
    });
    const body = await res.text();
    if (!res.ok) {
      let error = `Hugging Face returned ${res.status}`;
      try {
        error = (JSON.parse(body) as { error?: string }).error ?? error;
      } catch {
        /* keep default */
      }
      if (indexed && (res.status === 503 || /index is loading/i.test(error))) return warming();
      return NextResponse.json({ error }, { status: res.status === 429 ? 429 : 502, headers: { "Cache-Control": "no-store" } });
    }
    return new NextResponse(body, { status: 200, headers: { "Content-Type": "application/json", "Cache-Control": CACHE } });
  } catch {
    if (indexed) return warming();
    return NextResponse.json({ error: "Hugging Face did not answer in time; try again." }, { status: 504, headers: { "Cache-Control": "no-store" } });
  }
}

/** Every row of a small dataset, 100 at a time through /rows (cached for an hour). */
async function loadAllRows(ds: HfQuery["ds"], config: string): Promise<ViewerRow[]> {
  const total = DATASETS[ds].configs.find((c) => c.id === config)?.rows ?? 0;
  const pages = Math.max(1, Math.ceil(total / 100));
  const chunks = await Promise.all(
    Array.from({ length: pages }, async (_, i) => {
      const params = new URLSearchParams({ dataset: DATASETS[ds].repo, config, split: "train", offset: String(i * 100), length: "100" });
      const res = await fetch(`${HF_SERVER}/rows?${params}`, {
        headers: { Accept: "application/json", "User-Agent": "openart-console" },
        signal: AbortSignal.timeout(20_000),
        next: { revalidate: 3600 },
      });
      if (!res.ok) throw new Error(`rows ${res.status}`);
      return ((await res.json()) as { rows: ViewerRow[] }).rows;
    }),
  );
  return chunks.flat();
}

function warming() {
  return NextResponse.json(
    {
      error: "Hugging Face is loading the search index for this dataset (it unloads after a quiet spell and can take a few minutes to come back). Browsing without search or filters works meanwhile.",
      warming: true,
    },
    { status: 503, headers: { "Cache-Control": "no-store", "Retry-After": "15" } },
  );
}
