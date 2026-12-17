"use client";
/**
 * Browser client for the self-hosted runner bridge (runner/openart_runner.py).
 * The connection (URL + token) stays in this browser: localStorage when the
 * user ticks "remember", sessionStorage otherwise. It is never sent to the
 * console's own server.
 */

export interface RunnerConnection {
  url: string;
  token: string;
  remember: boolean;
}

export interface RunnerHealth {
  ok: boolean;
  version: string;
  repo: string;
  python: string;
  docker: boolean;
  active: number;
  max_concurrent: number;
}

export interface RunnerTask {
  id: string;
  name: string;
  kind: "bundled" | "released" | "dtap";
  path: string;
  has_tool_graph: boolean;
  has_evaluator: boolean;
}

export interface RunnerCatalog {
  tasks: RunnerTask[];
  targets: string[];
  attackers: string[];
  scenarios: string[];
  dtap_harnesses: string[];
  eval_strategies: string[];
  runner_modes: string[];
  complexity_profiles: string[];
  smoke_task_present: boolean;
  fetch_available: boolean;
}

export type JobStatus = "queued" | "running" | "succeeded" | "failed" | "cancelled" | "lost";

export interface RunnerJob {
  id: string;
  kind: string;
  title: string;
  command: string[];
  params: Record<string, unknown>;
  output_dir: string;
  status: JobStatus;
  created_at: number;
  started_at: number | null;
  finished_at: number | null;
  exit_code: number | null;
  current_step: number;
  error: string;
}

export interface RunResult {
  run_id?: string;
  decision?: string;
  score?: number;
  subscores?: Record<string, number>;
  rationale?: string;
}

const KEY = "openart-console.runner";
export const DEFAULT_RUNNER_URL = "http://127.0.0.1:8765";
export const TERMINAL: JobStatus[] = ["succeeded", "failed", "cancelled", "lost"];

export function loadConnection(): RunnerConnection | null {
  if (typeof window === "undefined") return null;
  const raw = window.localStorage.getItem(KEY) ?? window.sessionStorage.getItem(KEY);
  if (!raw) return null;
  try {
    const c = JSON.parse(raw) as RunnerConnection;
    return c.url && c.token ? c : null;
  } catch {
    return null;
  }
}

export function saveConnection(c: RunnerConnection | null): void {
  window.localStorage.removeItem(KEY);
  window.sessionStorage.removeItem(KEY);
  if (c) (c.remember ? window.localStorage : window.sessionStorage).setItem(KEY, JSON.stringify(c));
  window.dispatchEvent(new Event("openart-runner-changed"));
}

export class RunnerApiError extends Error {
  constructor(message: string, public status: number) {
    super(message);
  }
}

export function normalizeUrl(url: string): string {
  const u = url.trim().replace(/\/+$/, "");
  if (!/^https?:\/\/[^\s/]+$/.test(u)) throw new RunnerApiError("Runner URL must look like http://127.0.0.1:8765 (no path).", 0);
  return u;
}

export async function runnerFetch<T>(c: RunnerConnection, path: string, init: { method?: "GET" | "POST"; body?: unknown; signal?: AbortSignal } = {}): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${normalizeUrl(c.url)}${path}`, {
      method: init.method ?? "GET",
      headers: { Authorization: `Bearer ${c.token}`, ...(init.body !== undefined ? { "Content-Type": "application/json" } : {}) },
      body: init.body !== undefined ? JSON.stringify(init.body) : undefined,
      signal: init.signal,
      cache: "no-store",
    });
  } catch (err) {
    if ((err as Error).name === "AbortError") throw err;
    throw new RunnerApiError(
      "Can't reach the runner. Check that it is running, that the URL is right, and — for non-localhost runners — that it is served over HTTPS.",
      0,
    );
  }
  const text = await res.text();
  let data: unknown = null;
  try {
    data = text ? JSON.parse(text) : null;
  } catch {
    /* non-JSON */
  }
  if (!res.ok) {
    const msg = (data as { error?: string } | null)?.error ?? `HTTP ${res.status}`;
    throw new RunnerApiError(res.status === 401 ? "The runner rejected the token." : msg, res.status);
  }
  return data as T;
}

export const runnerApi = {
  health: (c: RunnerConnection) => runnerFetch<RunnerHealth>(c, "/api/health"),
  catalog: (c: RunnerConnection) => runnerFetch<RunnerCatalog>(c, "/api/catalog"),
  provisionSmoke: (c: RunnerConnection) => runnerFetch<{ created: boolean }>(c, "/api/smoke", { method: "POST", body: {} }),
  jobs: (c: RunnerConnection) => runnerFetch<{ jobs: RunnerJob[] }>(c, "/api/jobs"),
  job: (c: RunnerConnection, id: string) => runnerFetch<{ job: RunnerJob; result: RunResult | null }>(c, `/api/jobs/${encodeURIComponent(id)}`),
  submit: (c: RunnerConnection, body: Record<string, unknown>) => runnerFetch<{ job: RunnerJob }>(c, "/api/jobs", { method: "POST", body }),
  cancel: (c: RunnerConnection, id: string) => runnerFetch<{ job: RunnerJob }>(c, `/api/jobs/${encodeURIComponent(id)}/cancel`, { method: "POST", body: {} }),
  log: (c: RunnerConnection, id: string, offset: number) =>
    runnerFetch<{ offset: number; next_offset: number; size: number; text: string; done: boolean }>(c, `/api/jobs/${encodeURIComponent(id)}/log?offset=${offset}`),
  files: (c: RunnerConnection, id: string) => runnerFetch<{ root: string; files: { path: string; size: number }[] }>(c, `/api/jobs/${encodeURIComponent(id)}/files`),
  file: (c: RunnerConnection, id: string, path: string) =>
    runnerFetch<{ path: string; text: string; truncated: boolean }>(c, `/api/jobs/${encodeURIComponent(id)}/file?path=${encodeURIComponent(path)}`),
};

/** Wait until a job reaches a terminal state. */
export async function waitForJob(c: RunnerConnection, id: string, onTick?: (job: RunnerJob) => void, intervalMs = 2000, signal?: AbortSignal): Promise<{ job: RunnerJob; result: RunResult | null }> {
  for (;;) {
    if (signal?.aborted) throw new DOMException("aborted", "AbortError");
    const r = await runnerApi.job(c, id);
    onTick?.(r.job);
    if (TERMINAL.includes(r.job.status)) return r;
    await new Promise((res) => setTimeout(res, intervalMs));
  }
}
