"use client";

import { useCallback, useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { DATASETS, hfDatasetUrl, type DatasetKey } from "@/lib/catalog";
import { chooseEndpoint, consoleApiUrl, type HfQuery } from "@/lib/hf";
import { Drawer, Segmented, fmtInt } from "./ui";

export type Row = Record<string, unknown>;

export interface Column {
  key: string;
  label: string;
  num?: boolean;
  width?: number | string;
  render?: (row: Row) => ReactNode;
}

export interface Facet {
  col: string;
  label: string;
  kind: "select" | "bool";
  options?: (config: string) => { value: string; label: string; n?: number }[];
}

interface Props {
  ds: DatasetKey;
  idKey: string;
  columns: Column[];
  facets: Facet[];
  sorts: { col: string; label: string }[];
  searchPlaceholder: string;
  detailTitle: (row: Row) => ReactNode;
  detailSubtitle?: (row: Row, config: string) => ReactNode;
  renderDetail: (row: Row, config: string) => ReactNode;
  pageSize?: number;
}

interface ApiResponse {
  rows?: { row_idx: number; row: Row }[];
  num_rows_total?: number;
  partial?: boolean;
  error?: string;
  warming?: boolean;
}

const WARM_RETRIES = 12;
const WARM_DELAY_MS = 15_000;

function readUrlState(ds: DatasetKey) {
  if (typeof window === "undefined") return null;
  const sp = new URLSearchParams(window.location.search);
  const eq: Record<string, string> = {};
  for (const [k, v] of sp.entries()) if (k.startsWith("f.")) eq[k.slice(2)] = v;
  const config = sp.get("config");
  return {
    config: config && DATASETS[ds].configs.some((c) => c.id === config) ? config : DATASETS[ds].configs[0]!.id,
    q: sp.get("q") ?? "",
    eq,
    sort: sp.get("sort") ?? "",
    dir: (sp.get("dir") === "asc" ? "asc" : "desc") as "asc" | "desc",
    page: Math.max(0, Number(sp.get("page") ?? "0") || 0),
  };
}

export default function DatasetExplorer(props: Props) {
  const { ds, idKey, columns, facets, sorts, searchPlaceholder, renderDetail, detailTitle, detailSubtitle } = props;
  const pageSize = props.pageSize ?? 25;
  const info = DATASETS[ds];

  const [ready, setReady] = useState(false);
  const [config, setConfig] = useState(info.configs[0]!.id);
  const [qInput, setQInput] = useState("");
  const [q, setQ] = useState("");
  const [eq, setEq] = useState<Record<string, string>>({});
  const [sort, setSort] = useState("");
  const [dir, setDir] = useState<"asc" | "desc">("desc");
  const [page, setPage] = useState(0);
  const [data, setData] = useState<ApiResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [selected, setSelected] = useState<Row | null>(null);
  const [reload, setReload] = useState(0);
  const [warmTries, setWarmTries] = useState(0);
  const warmRef = useRef(0);
  const abortRef = useRef<AbortController | null>(null);

  // hydrate from URL once
  useEffect(() => {
    const s = readUrlState(ds);
    if (s) {
      setConfig(s.config);
      setQInput(s.q);
      setQ(s.q);
      setEq(s.eq);
      setSort(s.sort);
      setDir(s.dir);
      setPage(s.page);
    }
    setReady(true);
  }, [ds]);

  // debounce search
  useEffect(() => {
    const t = setTimeout(() => {
      const next = qInput.trim();
      if (next !== q) {
        setQ(next);
        setPage(0);
      }
    }, 350);
    return () => clearTimeout(t);
  }, [qInput, q]);

  const query: HfQuery = useMemo(() => {
    const cleanEq = Object.fromEntries(Object.entries(eq).filter(([, v]) => v));
    const hasWhereOrSort = Object.keys(cleanEq).length > 0 || !!sort;
    return {
      ds,
      config,
      ep: chooseEndpoint(q, hasWhereOrSort),
      offset: page * pageSize,
      length: pageSize,
      q: q || undefined,
      eq: cleanEq,
      sort: sort || undefined,
      dir,
    };
  }, [ds, config, q, eq, sort, dir, page, pageSize]);

  // sync URL
  useEffect(() => {
    if (!ready) return;
    const sp = new URLSearchParams();
    if (config !== info.configs[0]!.id) sp.set("config", config);
    if (q) sp.set("q", q);
    for (const [k, v] of Object.entries(eq)) if (v) sp.set(`f.${k}`, v);
    if (sort) {
      sp.set("sort", sort);
      sp.set("dir", dir);
    }
    if (page) sp.set("page", String(page));
    const s = sp.toString();
    window.history.replaceState(null, "", s ? `?${s}` : window.location.pathname);
  }, [ready, config, q, eq, sort, dir, page, info.configs]);

  // fetch
  useEffect(() => {
    if (!ready) return;
    abortRef.current?.abort();
    const ctrl = new AbortController();
    abortRef.current = ctrl;
    let retry: ReturnType<typeof setTimeout> | undefined;
    setLoading(true);
    setError("");
    fetch(consoleApiUrl(query), { signal: ctrl.signal })
      .then(async (r) => {
        const body = (await r.json().catch(() => ({}))) as ApiResponse;
        if (!r.ok) throw Object.assign(new Error(body.error ?? `HTTP ${r.status}`), { warming: body.warming === true });
        return body;
      })
      .then((body) => {
        setData(body);
        warmRef.current = 0;
        setWarmTries(0);
        setLoading(false);
      })
      .catch((err: Error & { warming?: boolean }) => {
        if (err.name === "AbortError") return;
        setError(err.message);
        setLoading(false);
        if (err.warming) {
          warmRef.current += 1;
          setWarmTries(warmRef.current);
          if (warmRef.current <= WARM_RETRIES) retry = setTimeout(() => setReload((x) => x + 1), WARM_DELAY_MS);
        }
      });
    return () => {
      ctrl.abort();
      if (retry) clearTimeout(retry);
    };
  }, [ready, query, reload]);

  // a new query starts a fresh warm-up budget
  useEffect(() => {
    warmRef.current = 0;
    setWarmTries(0);
  }, [query]);

  const total = data?.num_rows_total ?? 0;
  const pages = Math.max(1, Math.ceil(total / pageSize));
  const rows = data?.rows ?? [];
  const currentConfig = info.configs.find((c) => c.id === config)!;
  const close = useCallback(() => setSelected(null), []);
  const activeFilters = Object.values(eq).filter(Boolean).length + (q ? 1 : 0);

  return (
    <>
      <div className="card">
        {info.configs.length > 1 ? (
          <div className="toolbar" style={{ justifyContent: "space-between" }}>
            <Segmented
              label="Dataset config"
              value={config}
              onChange={(v) => {
                setConfig(v);
                setEq({});
                setPage(0);
              }}
              options={info.configs.map((c) => ({ id: c.id, label: c.label, n: fmtInt(c.rows) }))}
            />
            <span className="hint">{currentConfig.note}</span>
          </div>
        ) : null}
        <div className="toolbar">
          <input
            className="grow"
            type="search"
            placeholder={searchPlaceholder}
            value={qInput}
            onChange={(e) => setQInput(e.target.value)}
            aria-label="Search"
          />
          {facets.map((f) => {
            const opts = f.options?.(config) ?? [];
            return (
              <select
                key={f.col}
                aria-label={f.label}
                value={eq[f.col] ?? ""}
                onChange={(e) => {
                  setEq((prev) => ({ ...prev, [f.col]: e.target.value }));
                  setPage(0);
                }}
              >
                <option value="">{f.label}: any</option>
                {f.kind === "bool" ? (
                  <>
                    <option value="true">{f.label}: yes</option>
                    <option value="false">{f.label}: no</option>
                  </>
                ) : (
                  opts.map((o) => (
                    <option key={o.value} value={o.value}>
                      {o.label}
                      {o.n !== undefined ? ` (${o.n.toLocaleString()})` : ""}
                    </option>
                  ))
                )}
              </select>
            );
          })}
          {sorts.length ? (
            <select
              aria-label="Sort"
              value={sort ? `${sort}:${dir}` : ""}
              onChange={(e) => {
                const [c, d] = e.target.value.split(":");
                setSort(c ?? "");
                setDir(d === "asc" ? "asc" : "desc");
                setPage(0);
              }}
            >
              <option value="">Sort: dataset order</option>
              {sorts.flatMap((s) => [
                <option key={`${s.col}:desc`} value={`${s.col}:desc`}>
                  {s.label} ↓
                </option>,
                <option key={`${s.col}:asc`} value={`${s.col}:asc`}>
                  {s.label} ↑
                </option>,
              ])}
            </select>
          ) : null}
          {activeFilters || sort ? (
            <button
              className="btn btn-ghost btn-sm"
              onClick={() => {
                setQInput("");
                setQ("");
                setEq({});
                setSort("");
                setPage(0);
              }}
            >
              Reset
            </button>
          ) : null}
        </div>

        {error ? (
          <div className="card-pad">
            {warmTries > 0 && warmTries <= WARM_RETRIES ? (
              <div className="notice">
                <div>
                  <b>Search is warming up.</b> {error} Retrying every 15 s (attempt {warmTries} of {WARM_RETRIES})…{" "}
                  <button
                    className="btn btn-sm"
                    style={{ marginLeft: 8 }}
                    onClick={() => {
                      setQInput("");
                      setQ("");
                      setEq({});
                      setSort("");
                      setPage(0);
                    }}
                  >
                    Browse without filters
                  </button>
                </div>
              </div>
            ) : (
              <div className="notice bad">
                <div>
                  <b>Couldn&apos;t load rows.</b> {error}{" "}
                  <button
                    className="btn btn-sm"
                    style={{ marginLeft: 8 }}
                    onClick={() => {
                      warmRef.current = 0;
                      setWarmTries(0);
                      setReload((n) => n + 1);
                    }}
                  >
                    Retry
                  </button>
                </div>
              </div>
            )}
          </div>
        ) : null}

        <div className="table-wrap" aria-busy={loading}>
          <table>
            <thead>
              <tr>
                {columns.map((c) => (
                  <th key={c.key} className={c.num ? "num" : ""} style={c.width ? { width: c.width } : undefined}>
                    {c.label}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {loading && !rows.length
                ? Array.from({ length: 8 }).map((_, i) => (
                    <tr key={i}>
                      {columns.map((c) => (
                        <td key={c.key}>
                          <div className="skeleton" style={{ width: c.num ? 40 : "80%", marginLeft: c.num ? "auto" : 0 }} />
                        </td>
                      ))}
                    </tr>
                  ))
                : rows.map(({ row, row_idx }) => (
                    <tr
                      key={`${row_idx}-${String(row[idKey])}`}
                      className="clickable"
                      tabIndex={0}
                      onClick={() => setSelected(row)}
                      onKeyDown={(e) => (e.key === "Enter" || e.key === " ") && (e.preventDefault(), setSelected(row))}
                      style={{ opacity: loading ? 0.55 : 1 }}
                    >
                      {columns.map((c) => (
                        <td key={c.key} className={c.num ? "num" : ""}>
                          {c.render ? c.render(row) : c.num ? fmtInt(row[c.key] as number) : String(row[c.key] ?? "—")}
                        </td>
                      ))}
                    </tr>
                  ))}
            </tbody>
          </table>
          {!loading && !error && rows.length === 0 ? <div className="empty">No rows match. Try a broader search or reset the filters.</div> : null}
        </div>
        <div className="pager">
          <span>
            {total ? (
              <>
                {fmtInt(page * pageSize + 1)}–{fmtInt(Math.min(total, (page + 1) * pageSize))} of <b style={{ color: "var(--text)" }}>{fmtInt(total)}</b>
                {data?.partial ? " (partial search index)" : ""}
              </>
            ) : loading ? (
              "Loading…"
            ) : (
              "0 rows"
            )}
          </span>
          <span className="row">
            <a className="small" href={hfDatasetUrl(ds)} target="_blank" rel="noreferrer">
              {info.repo} ↗
            </a>
            <button className="btn btn-sm" disabled={page === 0 || loading} onClick={() => setPage((p) => Math.max(0, p - 1))}>
              ← Prev
            </button>
            <span className="mono">
              {page + 1} / {fmtInt(pages)}
            </span>
            <button className="btn btn-sm" disabled={page + 1 >= pages || loading} onClick={() => setPage((p) => p + 1)}>
              Next →
            </button>
          </span>
        </div>
      </div>

      <Drawer open={!!selected} onClose={close} title={selected ? detailTitle(selected) : ""} subtitle={selected && detailSubtitle ? detailSubtitle(selected, config) : undefined}>
        {selected ? renderDetail(selected, config) : null}
      </Drawer>
    </>
  );
}
