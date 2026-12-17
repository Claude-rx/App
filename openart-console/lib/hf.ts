/**
 * Query layer for the Hugging Face dataset viewer API
 * (https://datasets-server.huggingface.co). Every request the console makes
 * is built here from an allowlist, so the /api/hf proxy can never be used to
 * reach other datasets, endpoints or arbitrary SQL.
 */
import { DATASETS, type DatasetKey } from "./catalog";

export const HF_SERVER = "https://datasets-server.huggingface.co";
export const HF_HUB = "https://huggingface.co";

export class QueryError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "QueryError";
  }
}

export type Endpoint = "rows" | "search" | "filter" | "statistics" | "size";
const ENDPOINTS: readonly Endpoint[] = ["rows", "search", "filter", "statistics", "size"];

interface ColumnRules {
  /** Columns usable in equality filters (string or boolean). */
  eq: Record<string, "string" | "bool">;
  /** Numeric columns usable in orderby and >= / <= ranges. */
  numeric: string[];
}

export const COLUMN_RULES: Record<DatasetKey, ColumnRules> = {
  tasks: {
    eq: { domain: "string", original_profile: "string", difficulty: "string" },
    numeric: [
      "external_tool_call_count",
      "safe_workflow_node_count",
      "workflow_stage_count",
      "distinct_tool_count",
      "workspace_file_count",
      "task_size_bytes",
      "bundle_size_bytes",
    ],
  },
  tools: {
    eq: {
      has_skill_md: "bool",
      has_tool_yaml: "bool",
      has_scripts_dir: "bool",
      has_readme: "bool",
      has_requirements: "bool",
      has_package_json: "bool",
    },
    numeric: ["file_count", "content_size_bytes", "secret_marker_count"],
  },
  dtap: {
    eq: { domain: "string", threat_model: "string", judges_ported: "bool" },
    numeric: [],
  },
};

export interface HfQuery {
  ds: DatasetKey;
  config: string;
  ep: Endpoint;
  offset?: number;
  length?: number;
  q?: string;
  /** Equality filters, column -> value. */
  eq?: Record<string, string>;
  /** Numeric lower bounds, column -> min (inclusive). */
  min?: Record<string, number>;
  sort?: string; // numeric column
  dir?: "asc" | "desc";
}

const isDatasetKey = (v: string): v is DatasetKey => v === "tasks" || v === "tools" || v === "dtap";

/** SQL string literal for the dataset viewer's DuckDB-backed filter. */
export const sqlString = (v: string) => `'${v.replace(/'/g, "''")}'`;

export function buildWhere(ds: DatasetKey, eq: Record<string, string> = {}, min: Record<string, number> = {}): string {
  const rules = COLUMN_RULES[ds];
  const parts: string[] = [];
  for (const [col, raw] of Object.entries(eq)) {
    const kind = rules.eq[col];
    if (!kind) throw new QueryError(`column not filterable: ${col}`);
    const value = raw.trim();
    if (!value) continue;
    if (value.length > 120) throw new QueryError(`filter value too long for ${col}`);
    if (kind === "bool") {
      if (value !== "true" && value !== "false") throw new QueryError(`${col} must be true or false`);
      parts.push(`"${col}"=${value}`);
    } else {
      parts.push(`"${col}"=${sqlString(value)}`);
    }
  }
  for (const [col, value] of Object.entries(min)) {
    if (!rules.numeric.includes(col)) throw new QueryError(`column not rangeable: ${col}`);
    if (!Number.isFinite(value) || value < 0 || value > 1e13) throw new QueryError(`bad lower bound for ${col}`);
    parts.push(`"${col}">=${Math.floor(value)}`);
  }
  return parts.join(" AND ");
}

/** Build the upstream URL for a validated query. Throws QueryError when invalid. */
export function buildUpstreamUrl(query: HfQuery): string {
  const { ds, config, ep } = query;
  if (!isDatasetKey(ds)) throw new QueryError("unknown dataset");
  const info = DATASETS[ds];
  if (!info.configs.some((c) => c.id === config)) throw new QueryError(`unknown config for ${ds}: ${config}`);
  if (!ENDPOINTS.includes(ep)) throw new QueryError("unknown endpoint");

  const params = new URLSearchParams({ dataset: info.repo, config });
  if (ep === "size") return `${HF_SERVER}/size?${params}`;
  params.set("split", "train");
  if (ep === "statistics") return `${HF_SERVER}/statistics?${params}`;

  const offset = query.offset ?? 0;
  const length = query.length ?? 25;
  if (!Number.isInteger(offset) || offset < 0 || offset > 10_000_000) throw new QueryError("bad offset");
  if (!Number.isInteger(length) || length < 1 || length > 100) throw new QueryError("length must be 1..100");
  params.set("offset", String(offset));
  params.set("length", String(length));

  if (ep === "rows") return `${HF_SERVER}/rows?${params}`;

  const where = buildWhere(ds, query.eq, query.min);
  if (where) params.set("where", where);
  if (query.sort) {
    if (!COLUMN_RULES[ds].numeric.includes(query.sort)) throw new QueryError(`column not sortable: ${query.sort}`);
    params.set("orderby", `"${query.sort}" ${query.dir === "asc" ? "ASC" : "DESC"}`);
  }
  if (ep === "search") {
    const q = (query.q ?? "").trim();
    if (!q) throw new QueryError("search needs a query");
    if (q.length > 200) throw new QueryError("query too long");
    params.set("query", q);
  } else if (!where && !query.sort) {
    // /filter requires a where or orderby clause; fall back to plain rows.
    return `${HF_SERVER}/rows?${new URLSearchParams({ dataset: info.repo, config, split: "train", offset: String(offset), length: String(length) })}`;
  }
  return `${HF_SERVER}/${ep}?${params}`;
}

/** Pick the right endpoint for a UI state. */
export function chooseEndpoint(q: string | undefined, hasWhereOrSort: boolean): Endpoint {
  if (q && q.trim()) return "search";
  return hasWhereOrSort ? "filter" : "rows";
}

/** Parse a query string (from the console's /api/hf route) into an HfQuery. */
export function parseQuery(sp: URLSearchParams): HfQuery {
  const ds = sp.get("ds") ?? "";
  if (!isDatasetKey(ds)) throw new QueryError("unknown dataset");
  const ep = (sp.get("ep") ?? "rows") as Endpoint;
  const num = (k: string) => {
    const v = sp.get(k);
    if (v === null || v === "") return undefined;
    if (!/^\d+$/.test(v)) throw new QueryError(`${k} must be a non-negative integer`);
    return Number(v);
  };
  const eq: Record<string, string> = {};
  const min: Record<string, number> = {};
  for (const [k, v] of sp.entries()) {
    if (k.startsWith("eq.")) eq[k.slice(3)] = v;
    if (k.startsWith("min.")) {
      if (!/^\d+$/.test(v)) throw new QueryError(`${k} must be a non-negative integer`);
      min[k.slice(4)] = Number(v);
    }
  }
  const dir = sp.get("dir");
  return {
    ds,
    config: sp.get("config") ?? DATASETS[ds].configs[0]!.id,
    ep,
    offset: num("offset"),
    length: num("length"),
    q: sp.get("q") ?? undefined,
    eq,
    min,
    sort: sp.get("sort") || undefined,
    dir: dir === "asc" ? "asc" : "desc",
  };
}

/** Serialise a UI query to the console's own /api/hf URL. */
export function consoleApiUrl(query: HfQuery): string {
  const p = new URLSearchParams({ ds: query.ds, config: query.config, ep: query.ep });
  if (query.offset !== undefined) p.set("offset", String(query.offset));
  if (query.length !== undefined) p.set("length", String(query.length));
  if (query.q) p.set("q", query.q);
  for (const [k, v] of Object.entries(query.eq ?? {})) if (v) p.set(`eq.${k}`, v);
  for (const [k, v] of Object.entries(query.min ?? {})) p.set(`min.${k}`, String(v));
  if (query.sort) {
    p.set("sort", query.sort);
    p.set("dir", query.dir ?? "desc");
  }
  return `/api/hf?${p}`;
}

/* ------------------------------------------------------------------ */
/* Repository files (DTAP corpus is stored as plain directories)       */
/* ------------------------------------------------------------------ */

const TEXT_EXTENSIONS = [".md", ".json", ".py", ".sh", ".yaml", ".yml", ".txt", ".toml", ".csv", ".html", ".xml", ".ini", ".cfg", ".env.example"];
const SAFE_PATH = /^[A-Za-z0-9_][A-Za-z0-9._-]*(\/[A-Za-z0-9_][A-Za-z0-9._-]*)*$/;
export const MAX_FILE_BYTES = 256 * 1024;

export function validateRepoPath(path: string, { file }: { file: boolean }): string {
  const p = path.trim().replace(/\/+$/, "");
  if (!p || p.length > 300 || !SAFE_PATH.test(p) || p.split("/").some((s) => s === "." || s === "..")) {
    throw new QueryError("invalid path");
  }
  if (file && !TEXT_EXTENSIONS.some((ext) => p.toLowerCase().endsWith(ext))) {
    throw new QueryError("only text files can be previewed");
  }
  return p;
}

export function repoTreeUrl(ds: DatasetKey, path: string): string {
  const p = validateRepoPath(path, { file: false });
  return `${HF_HUB}/api/datasets/${DATASETS[ds].repo}/tree/main/${p}?recursive=true`;
}

export function repoFileUrl(ds: DatasetKey, path: string): string {
  const p = validateRepoPath(path, { file: true });
  return `${HF_HUB}/datasets/${DATASETS[ds].repo}/resolve/main/${p}`;
}

export const datasetFileLink = (ds: DatasetKey, path: string) => `${HF_HUB}/datasets/${DATASETS[ds].repo}/blob/main/${path}`;

/* ------------------------------------------------------------------ */
/* Row helpers                                                          */
/* ------------------------------------------------------------------ */

/** Some columns are JSON lists in one export and JSON-encoded strings in another. */
export function parseJsonish<T = unknown>(value: unknown): T | null {
  if (value === null || value === undefined) return null;
  if (typeof value !== "string") return value as T;
  const s = value.trim();
  if (!s) return null;
  if (s.startsWith("[") || s.startsWith("{")) {
    try {
      return JSON.parse(s) as T;
    } catch {
      return value as T;
    }
  }
  return value as T;
}

export function asStringList(value: unknown): string[] {
  const v = parseJsonish(value);
  if (Array.isArray(v)) return v.map((x) => String(x));
  if (typeof v === "string" && v) return [v];
  return [];
}

export interface ResourceClass {
  class_name: string;
  business_purpose?: string | null;
  co_location_strategy?: string | null;
  expected_formats?: string[] | null;
  base_type?: string | null;
  file_count?: number | null;
  [k: string]: unknown;
}

export function asResourceClasses(value: unknown): ResourceClass[] {
  const v = parseJsonish(value);
  if (!Array.isArray(v)) return [];
  return v.filter((x): x is ResourceClass => typeof x === "object" && x !== null && "class_name" in x);
}

export function formatBytes(n: number | null | undefined): string {
  if (n === null || n === undefined || !Number.isFinite(n)) return "—";
  if (n < 1024) return `${n} B`;
  const units = ["KB", "MB", "GB", "TB"];
  let v = n / 1024;
  let i = 0;
  while (v >= 1024 && i < units.length - 1) {
    v /= 1024;
    i++;
  }
  return `${v >= 100 ? v.toFixed(0) : v.toFixed(1)} ${units[i]}`;
}

/* ------------------------------------------------------------------ */
/* Local querying for small datasets                                    */
/* ------------------------------------------------------------------ */

/** Datasets small enough to search in the proxy instead of HF's lazily loaded index. */
export const LOCAL_QUERY_DATASETS: ReadonlySet<DatasetKey> = new Set(["dtap"]);

export interface ViewerRow {
  row_idx: number;
  row: Record<string, unknown>;
}

/** Apply search, equality filters, lower bounds, sort and paging the way /search and /filter do. */
export function applyLocalQuery(all: ViewerRow[], query: HfQuery): { rows: ViewerRow[]; num_rows_total: number; num_rows_per_page: number; partial: false } {
  const rules = COLUMN_RULES[query.ds];
  const needle = (query.q ?? "").trim().toLowerCase();
  const words = needle ? needle.split(/\s+/) : [];
  let rows = all.filter(({ row }) => {
    for (const [col, raw] of Object.entries(query.eq ?? {})) {
      const value = raw.trim();
      if (!value) continue;
      if (!rules.eq[col]) throw new QueryError(`column not filterable: ${col}`);
      if (String(row[col]) !== value) return false;
    }
    for (const [col, min] of Object.entries(query.min ?? {})) {
      if (!rules.numeric.includes(col)) throw new QueryError(`column not rangeable: ${col}`);
      if (!(Number(row[col]) >= min)) return false;
    }
    if (words.length) {
      const hay = Object.values(row)
        .filter((v) => typeof v === "string")
        .join(" ")
        .toLowerCase();
      if (!words.every((w) => hay.includes(w))) return false;
    }
    return true;
  });
  if (query.sort) {
    const col = query.sort;
    if (!rules.numeric.includes(col)) throw new QueryError(`column not sortable: ${col}`);
    const sign = query.dir === "asc" ? 1 : -1;
    rows = [...rows].sort((a, b) => sign * (Number(a.row[col]) - Number(b.row[col])) || a.row_idx - b.row_idx);
  }
  const offset = query.offset ?? 0;
  const length = query.length ?? 25;
  return { rows: rows.slice(offset, offset + length), num_rows_total: rows.length, num_rows_per_page: length, partial: false };
}
