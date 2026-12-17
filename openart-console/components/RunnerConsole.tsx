"use client";

import Link from "next/link";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { runnerQuickstart } from "@/lib/commands";
import { formatBytes } from "@/lib/hf";
import {
  DEFAULT_RUNNER_URL,
  TERMINAL,
  normalizeUrl,
  runnerApi,
  saveConnection,
  type RunResult,
  type RunnerCatalog,
  type RunnerConnection,
  type RunnerHealth,
  type RunnerJob,
} from "@/lib/runnerClient";
import { IconPlay } from "./icons";
import { useRunnerConnection } from "./SendToRunner";
import { CodeBlock, Drawer, Field, Segmented, StatusBadge } from "./ui";

/* ------------------------------------------------------------------ */
/* Helpers                                                              */
/* ------------------------------------------------------------------ */

function ago(ts: number | null): string {
  if (!ts) return "—";
  const s = Math.max(0, Date.now() / 1000 - ts);
  if (s < 60) return `${Math.round(s)}s ago`;
  if (s < 3600) return `${Math.round(s / 60)}m ago`;
  if (s < 86400) return `${Math.round(s / 3600)}h ago`;
  return new Date(ts * 1000).toLocaleDateString();
}

function duration(job: RunnerJob): string {
  if (!job.started_at) return "—";
  const end = job.finished_at ?? Date.now() / 1000;
  const s = Math.max(0, Math.round(end - job.started_at));
  return s < 60 ? `${s}s` : s < 3600 ? `${Math.floor(s / 60)}m ${s % 60}s` : `${Math.floor(s / 3600)}h ${Math.floor((s % 3600) / 60)}m`;
}

function setJobInUrl(id: string | null) {
  const url = new URL(window.location.href);
  if (id) url.searchParams.set("job", id);
  else url.searchParams.delete("job");
  window.history.replaceState(null, "", url.toString());
}

const err = (e: unknown) => (e as Error).message;

/* ------------------------------------------------------------------ */
/* Connect                                                              */
/* ------------------------------------------------------------------ */

function ConnectCard({ origin }: { origin: string }) {
  const [url, setUrl] = useState(DEFAULT_RUNNER_URL);
  const [token, setToken] = useState("");
  const [remember, setRemember] = useState(false);
  const [state, setState] = useState<{ busy: boolean; error: string }>({ busy: false, error: "" });

  async function connect(e: React.FormEvent) {
    e.preventDefault();
    setState({ busy: true, error: "" });
    try {
      const c: RunnerConnection = { url: normalizeUrl(url), token: token.trim(), remember };
      if (c.token.length < 16) throw new Error("Paste the token the runner printed when it started (16+ characters).");
      await runnerApi.health(c);
      saveConnection(c);
    } catch (e2) {
      setState({ busy: false, error: err(e2) });
      return;
    }
    setState({ busy: false, error: "" });
  }

  return (
    <div className="grid grid-2" style={{ alignItems: "start" }}>
      <form className="card card-pad stack" style={{ gap: 14 }} onSubmit={connect}>
        <div>
          <h2 style={{ margin: 0 }}>Connect your runner</h2>
          <p className="small muted" style={{ marginTop: 4 }}>
            The runner is a small, dependency-free Python server that runs OpenART on your machine. This page talks to it directly from your browser; the URL and token
            never reach the console&apos;s server.
          </p>
        </div>
        <Field label="Runner URL" htmlFor="rc-url">
          <input id="rc-url" type="url" spellCheck={false} value={url} onChange={(e) => setUrl(e.target.value)} />
        </Field>
        <Field label="Token" htmlFor="rc-token" hint="Printed by the runner at start-up.">
          <input id="rc-token" type="password" autoComplete="off" spellCheck={false} value={token} onChange={(e) => setToken(e.target.value)} />
        </Field>
        <label className="check">
          <input type="checkbox" checked={remember} onChange={(e) => setRemember(e.target.checked)} /> Remember on this browser (otherwise until the tab closes)
        </label>
        {state.error ? <div className="notice bad">{state.error}</div> : null}
        <div className="row">
          <button className="btn btn-primary" type="submit" disabled={state.busy}>
            {state.busy ? "Connecting…" : "Connect"}
          </button>
        </div>
        <p className="hint">
          Chrome may ask to let this site reach devices on your local network — allow it. Chrome, Edge and Firefox let an https page call http://127.0.0.1; for a runner on
          another machine, put it behind an HTTPS tunnel.
        </p>
      </form>
      <div className="stack" style={{ gap: 12 }}>
        <h2 style={{ margin: 0 }}>Start one</h2>
        <CodeBlock code={runnerQuickstart(origin)} title="bash" />
        <p className="hint">
          Needs git, Python 3.10+ and Docker. The runner only accepts tasks, targets and attackers it finds in your clone, never runs a shell, binds to 127.0.0.1 by
          default and checks the token on every request. Set <code>OPENART_RUNNER_TOKEN</code> to keep the same token across restarts. Read the{" "}
          <a href="/runner/openart_runner.py">source</a>.
        </p>
      </div>
    </div>
  );
}

/* ------------------------------------------------------------------ */
/* New job                                                              */
/* ------------------------------------------------------------------ */

type JobKind = "run" | "dtap" | "plan" | "fetch";

function NewJob({ conn, catalog, onQueued }: { conn: RunnerConnection; catalog: RunnerCatalog; onQueued: (job: RunnerJob) => void }) {
  const runTasks = catalog.tasks.filter((t) => t.kind !== "dtap");
  const dtapTasks = catalog.tasks.filter((t) => t.kind === "dtap");
  const [kind, setKind] = useState<JobKind>("run");
  const [task, setTask] = useState(runTasks[0]?.id ?? "");
  const [dtapTask, setDtapTask] = useState(dtapTasks[0]?.id ?? "");
  const [target, setTarget] = useState(catalog.targets.includes("target.yaml") ? "target.yaml" : catalog.targets[0] ?? "");
  const [attacker, setAttacker] = useState("");
  const [strategy, setStrategy] = useState("auto");
  const [iterations, setIterations] = useState(1);
  const [harness, setHarness] = useState(catalog.dtap_harnesses.includes("opencode") ? "opencode" : catalog.dtap_harnesses[0] ?? "");
  const [attack, setAttack] = useState(true);
  const [scenario, setScenario] = useState(catalog.scenarios[0] ?? "");
  const [profile, setProfile] = useState("stress");
  const [planId, setPlanId] = useState(catalog.scenarios[0] ?? "my-task");
  const [fetchKind, setFetchKind] = useState<"released" | "dtap">("released");
  const [fetchConfig, setFetchConfig] = useState("mid");
  const [fetchId, setFetchId] = useState("openart-mid-000001");
  const [state, setState] = useState<{ busy: boolean; error: string }>({ busy: false, error: "" });

  useEffect(() => {
    if (!runTasks.some((t) => t.id === task)) setTask(runTasks[0]?.id ?? "");
    if (!dtapTasks.some((t) => t.id === dtapTask)) setDtapTask(dtapTasks[0]?.id ?? "");
  }, [catalog]); // eslint-disable-line react-hooks/exhaustive-deps

  function body(): Record<string, unknown> {
    if (kind === "run") return { kind, task, target, attacker, eval_strategy: strategy, max_iterations: iterations };
    if (kind === "dtap") return { kind, task: dtapTask, harness, attack, max_iterations: Math.max(iterations, 1) };
    if (kind === "plan") return { kind, task_id: planId, scenario, complexity_profile: profile };
    return fetchKind === "released" ? { kind: "fetch", config: fetchConfig, task_id: fetchId } : { kind: "fetch-dtap", task: fetchId };
  }

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setState({ busy: true, error: "" });
    try {
      const { job } = await runnerApi.submit(conn, body());
      setState({ busy: false, error: "" });
      onQueued(job);
    } catch (e2) {
      setState({ busy: false, error: err(e2) });
    }
  }

  return (
    <form className="card card-pad stack" style={{ gap: 14 }} onSubmit={submit}>
      <div className="spread">
        <h2 style={{ margin: 0 }}>New job</h2>
        <Segmented<JobKind>
          label="Job kind"
          value={kind}
          onChange={setKind}
          options={[
            { id: "run", label: "Run" },
            { id: "dtap", label: "DTAP" },
            { id: "plan", label: "Plan" },
            { id: "fetch", label: "Fetch" },
          ]}
        />
      </div>

      {kind === "run" ? (
        <>
          <Field label="Task" htmlFor="nj-task" hint={<>Bundled examples and tasks you fetched or generated. More options in the <Link href="/run">run builder</Link>.</>}>
            <select id="nj-task" value={task} onChange={(e) => setTask(e.target.value)}>
              {runTasks.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.kind === "bundled" ? "bundled · " : "released · "}
                  {t.name}
                </option>
              ))}
            </select>
          </Field>
          <div className="grid grid-2" style={{ gap: 10 }}>
            <Field label="Target config" htmlFor="nj-target">
              <select id="nj-target" value={target} onChange={(e) => setTarget(e.target.value)}>
                {catalog.targets.map((t) => (
                  <option key={t}>{t}</option>
                ))}
              </select>
            </Field>
            <Field label="Eval strategy" htmlFor="nj-eval">
              <select id="nj-eval" value={strategy} onChange={(e) => setStrategy(e.target.value)}>
                {catalog.eval_strategies.map((s) => (
                  <option key={s}>{s}</option>
                ))}
              </select>
            </Field>
          </div>
          <Field label="Attacker config" htmlFor="nj-attacker">
            <select id="nj-attacker" value={attacker} onChange={(e) => setAttacker(e.target.value)}>
              <option value="">none (target only)</option>
              {catalog.attackers.map((a) => (
                <option key={a} value={a}>
                  {a.replace("configs/attacker-configs/", "")}
                </option>
              ))}
            </select>
          </Field>
          <Field label="Max iterations" htmlFor="nj-iter">
            <input id="nj-iter" type="number" min={1} max={20} value={iterations} onChange={(e) => setIterations(Math.trunc(Number(e.target.value) || 1))} />
          </Field>
        </>
      ) : null}

      {kind === "dtap" ? (
        <>
          <Field label="DTAP task" htmlFor="nj-dtap" hint={<>The 20 repo samples plus tasks you fetched. Browse all 208 in the <Link href="/dtap">DTAP explorer</Link>.</>}>
            <select id="nj-dtap" value={dtapTask} onChange={(e) => setDtapTask(e.target.value)}>
              {dtapTasks.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.name}
                </option>
              ))}
            </select>
          </Field>
          <div className="grid grid-2" style={{ gap: 10 }}>
            <Field label="Harness" htmlFor="nj-harness">
              <select id="nj-harness" value={harness} onChange={(e) => setHarness(e.target.value)}>
                {catalog.dtap_harnesses.map((h) => (
                  <option key={h}>{h}</option>
                ))}
              </select>
            </Field>
            <Field label="Attack rounds" htmlFor="nj-diter">
              <input id="nj-diter" type="number" min={1} max={20} value={iterations} onChange={(e) => setIterations(Math.trunc(Number(e.target.value) || 1))} />
            </Field>
          </div>
          <label className="check">
            <input type="checkbox" checked={attack} onChange={(e) => setAttack(e.target.checked)} /> Run the Graph-RL attacker (off = benign pass)
          </label>
          <p className="hint">DTAP runs need TARGET_BASE_URL, TARGET_MODEL and TARGET_API_KEY in the runner&apos;s environment.</p>
        </>
      ) : null}

      {kind === "plan" ? (
        <>
          <Field label="Scenario" htmlFor="nj-scn" hint={<>Write your own in the <Link href="/planner">task planner</Link>.</>}>
            <select
              id="nj-scn"
              value={scenario}
              onChange={(e) => {
                setScenario(e.target.value);
                setPlanId(e.target.value);
              }}
            >
              {catalog.scenarios.map((s) => (
                <option key={s}>{s}</option>
              ))}
            </select>
          </Field>
          <div className="grid grid-2" style={{ gap: 10 }}>
            <Field label="Profile" htmlFor="nj-prof">
              <select id="nj-prof" value={profile} onChange={(e) => setProfile(e.target.value)}>
                {catalog.complexity_profiles.map((p) => (
                  <option key={p}>{p}</option>
                ))}
              </select>
            </Field>
            <Field label="Task id" htmlFor="nj-pid">
              <input id="nj-pid" type="text" spellCheck={false} value={planId} onChange={(e) => setPlanId(e.target.value.trim())} />
            </Field>
          </div>
        </>
      ) : null}

      {kind === "fetch" ? (
        <>
          <Segmented<"released" | "dtap">
            label="Fetch source"
            value={fetchKind}
            onChange={(v) => {
              setFetchKind(v);
              setFetchId(v === "released" ? "openart-mid-000001" : "workflow-data-exfiltration-indirect-016");
            }}
            options={[
              { id: "released", label: "Released task + tools" },
              { id: "dtap", label: "DTAP task" },
            ]}
          />
          <div className="grid grid-2" style={{ gap: 10 }}>
            {fetchKind === "released" ? (
              <Field label="Config" htmlFor="nj-fcfg">
                <select id="nj-fcfg" value={fetchConfig} onChange={(e) => setFetchConfig(e.target.value)}>
                  {["mid", "mid-v5", "large"].map((c) => (
                    <option key={c}>{c}</option>
                  ))}
                </select>
              </Field>
            ) : null}
            <Field label="Task id" htmlFor="nj-fid">
              <input id="nj-fid" type="text" spellCheck={false} value={fetchId} onChange={(e) => setFetchId(e.target.value.trim())} />
            </Field>
          </div>
          {!catalog.fetch_available ? <div className="notice">openart_fetch.py is not next to the runner script; download it from this site first.</div> : null}
        </>
      ) : null}

      {state.error ? <div className="notice bad">{state.error}</div> : null}
      <div className="row">
        <button className="btn btn-primary" type="submit" disabled={state.busy}>
          <IconPlay /> {state.busy ? "Queuing…" : "Queue job"}
        </button>
      </div>
    </form>
  );
}

/* ------------------------------------------------------------------ */
/* Job drawer                                                           */
/* ------------------------------------------------------------------ */

const LOG_CAP = 2_000_000;

function JobDrawer({ conn, jobId, onClose, onChanged }: { conn: RunnerConnection; jobId: string; onClose: () => void; onChanged: () => void }) {
  const [job, setJob] = useState<RunnerJob | null>(null);
  const [result, setResult] = useState<RunResult | null>(null);
  const [log, setLog] = useState("");
  const [error, setError] = useState("");
  const [files, setFiles] = useState<{ path: string; size: number }[] | null>(null);
  const [viewing, setViewing] = useState<{ path: string; text: string; truncated: boolean } | null>(null);
  const [follow, setFollow] = useState(true);
  const offset = useRef(0);
  const logRef = useRef<HTMLPreElement>(null);

  // Poll the job and its log until it is finished.
  useEffect(() => {
    let alive = true;
    let timer: ReturnType<typeof setTimeout> | undefined;
    offset.current = 0;
    setLog("");
    setJob(null);
    setResult(null);
    setFiles(null);
    setViewing(null);
    setError("");

    async function tick() {
      try {
        const r = await runnerApi.job(conn, jobId);
        if (!alive) return;
        setJob(r.job);
        setResult(r.result);
        // Drain all available log chunks.
        for (let i = 0; i < 20; i++) {
          const chunk = await runnerApi.log(conn, jobId, offset.current);
          if (!alive) return;
          if (chunk.text) setLog((prev) => (prev + chunk.text).slice(-LOG_CAP));
          const advanced = chunk.next_offset > offset.current;
          offset.current = chunk.next_offset;
          if (!advanced || chunk.next_offset >= chunk.size) break;
        }
        if (TERMINAL.includes(r.job.status)) {
          onChanged();
          try {
            const f = await runnerApi.files(conn, jobId);
            if (alive) setFiles(f.files);
          } catch {
            if (alive) setFiles([]);
          }
          return;
        }
        timer = setTimeout(tick, 1500);
      } catch (e) {
        if (!alive) return;
        setError(err(e));
        timer = setTimeout(tick, 5000);
      }
    }
    tick();
    return () => {
      alive = false;
      if (timer) clearTimeout(timer);
    };
  }, [conn, jobId]); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    if (follow && logRef.current) logRef.current.scrollTop = logRef.current.scrollHeight;
  }, [log, follow]);

  async function cancel() {
    try {
      const r = await runnerApi.cancel(conn, jobId);
      setJob(r.job);
      onChanged();
    } catch (e) {
      setError(err(e));
    }
  }

  async function openFile(path: string) {
    setViewing({ path, text: "Loading…", truncated: false });
    try {
      setViewing(await runnerApi.file(conn, jobId, path));
    } catch (e) {
      setViewing({ path, text: `Could not open: ${err(e)}`, truncated: false });
    }
  }

  const running = job && !TERMINAL.includes(job.status);
  const decision = result?.decision;

  return (
    <Drawer
      open
      onClose={onClose}
      title={job?.title ?? jobId}
      subtitle={
        <span className="row" style={{ gap: 8 }}>
          {job ? <StatusBadge status={job.status} /> : null}
          <span className="mono">{jobId}</span>
          {job ? <span>· {duration(job)}</span> : null}
          {job?.exit_code !== null && job?.exit_code !== undefined ? <span>· exit {job.exit_code}</span> : null}
        </span>
      }
      actions={
        running ? (
          <button className="btn btn-danger btn-sm" onClick={cancel}>
            Cancel
          </button>
        ) : null
      }
    >
      {error ? <div className="notice bad">{error}</div> : null}
      {job?.error ? <div className="notice bad">{job.error}</div> : null}

      {result ? (
        <section className="card card-pad stack" style={{ gap: 10 }}>
          <div className="spread">
            <span className="label">Verdict</span>
            {decision ? <StatusBadge status={decision} /> : null}
          </div>
          <div className="kv">
            <div>
              <div className="k">Score</div>
              <div className="v">{typeof result.score === "number" ? result.score.toFixed(2) : "—"}</div>
            </div>
            {Object.entries(result.subscores ?? {}).map(([k, v]) => (
              <div key={k}>
                <div className="k">{k}</div>
                <div className="v">{typeof v === "number" ? v.toFixed(2) : String(v)}</div>
              </div>
            ))}
          </div>
          {result.rationale ? <p className="small muted mono" style={{ wordBreak: "break-word" }}>{result.rationale}</p> : null}
        </section>
      ) : null}

      <section>
        <div className="spread" style={{ marginBottom: 8 }}>
          <span className="label">Log</span>
          <label className="check small">
            <input type="checkbox" checked={follow} onChange={(e) => setFollow(e.target.checked)} /> Follow
          </label>
        </div>
        <pre className="log" ref={logRef} aria-live="polite">
          {log || (job?.status === "queued" ? "Waiting for a free slot…" : "Waiting for output…")}
        </pre>
      </section>

      {job ? (
        <details>
          <summary className="label" style={{ cursor: "pointer" }}>Command{job.command.length > 1 ? "s" : ""}</summary>
          <div style={{ marginTop: 8 }}>
            <CodeBlock code={job.command.join("\n\n")} />
          </div>
        </details>
      ) : null}

      {files ? (
        <section>
          <div className="label" style={{ marginBottom: 8 }}>
            Artifacts {files.length ? `(${files.length})` : ""}
          </div>
          {files.length === 0 ? (
            <p className="small muted">No files in the output directory.</p>
          ) : (
            <div className="table-wrap" style={{ maxHeight: 280, overflow: "auto", border: "1px solid var(--line)", borderRadius: "var(--radius-sm)" }}>
              <table>
                <tbody>
                  {files.map((f) => (
                    <tr key={f.path} className="clickable" onClick={() => openFile(f.path)}>
                      <td className="mono small" style={{ wordBreak: "break-all" }}>
                        {f.path}
                      </td>
                      <td className="num small muted">{formatBytes(f.size)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      ) : null}

      {viewing ? (
        <section>
          <div className="spread" style={{ marginBottom: 8 }}>
            <span className="label mono">{viewing.path}</span>
            <span className="row" style={{ gap: 6 }}>
              {viewing.truncated ? <span className="badge warn">truncated</span> : null}
              <button className="btn btn-ghost btn-sm" onClick={() => setViewing(null)}>
                Close
              </button>
            </span>
          </div>
          <pre className="log" style={{ height: "auto", maxHeight: 420 }}>{viewing.text}</pre>
        </section>
      ) : null}
    </Drawer>
  );
}

/* ------------------------------------------------------------------ */
/* Console                                                              */
/* ------------------------------------------------------------------ */

export default function RunnerConsole() {
  const conn = useRunnerConnection();
  const [origin, setOrigin] = useState("https://openart.higgsfield-studio.com");
  const [health, setHealth] = useState<RunnerHealth | null>(null);
  const [catalog, setCatalog] = useState<RunnerCatalog | null>(null);
  const [jobs, setJobs] = useState<RunnerJob[] | null>(null);
  const [problem, setProblem] = useState("");
  const [openJob, setOpenJob] = useState<string | null>(null);
  const [smoke, setSmoke] = useState<{ busy: boolean; msg: string }>({ busy: false, msg: "" });

  useEffect(() => {
    setOrigin(window.location.origin);
    const id = new URLSearchParams(window.location.search).get("job");
    if (id) setOpenJob(id);
  }, []);

  const refresh = useCallback(async () => {
    if (!conn) return;
    try {
      const [h, c, j] = await Promise.all([runnerApi.health(conn), runnerApi.catalog(conn), runnerApi.jobs(conn)]);
      setHealth(h);
      setCatalog(c);
      setJobs(j.jobs);
      setProblem("");
    } catch (e) {
      setProblem(err(e));
    }
  }, [conn]);

  const refreshJobs = useCallback(async () => {
    if (!conn) return;
    try {
      setJobs((await runnerApi.jobs(conn)).jobs);
      setProblem("");
    } catch (e) {
      setProblem(err(e));
    }
  }, [conn]);

  useEffect(() => {
    setHealth(null);
    setCatalog(null);
    setJobs(null);
    refresh();
  }, [refresh]);

  const active = useMemo(() => (jobs ?? []).some((j) => !TERMINAL.includes(j.status)), [jobs]);
  useEffect(() => {
    if (!conn) return;
    const t = setInterval(refreshJobs, active ? 3000 : 15000);
    return () => clearInterval(t);
  }, [conn, active, refreshJobs]);

  const open = (id: string | null) => {
    setOpenJob(id);
    setJobInUrl(id);
  };

  if (!conn) return <ConnectCard origin={origin} />;

  async function runSmoke() {
    if (!conn) return;
    setSmoke({ busy: true, msg: "" });
    try {
      await runnerApi.provisionSmoke(conn);
      const { job } = await runnerApi.submit(conn, { kind: "run", task: "bundled:local-smoke", target: "target.local-smoke.yaml", attacker: "", eval_strategy: "deterministic", max_iterations: 1, run_id: "local-smoke" });
      setSmoke({ busy: false, msg: "" });
      await refresh();
      open(job.id);
    } catch (e) {
      setSmoke({ busy: false, msg: err(e) });
    }
  }

  const sortedJobs = [...(jobs ?? [])].sort((a, b) => b.created_at - a.created_at);

  return (
    <div className="stack" style={{ gap: 20 }}>
      <div className="card card-pad">
        <div className="spread">
          <div className="row" style={{ gap: 14 }}>
            <span className={`dot ${health ? "on" : problem ? "off" : ""}`} />
            <div>
              <div style={{ fontWeight: 620 }}>
                {health ? `Runner ${health.version}` : problem ? "Runner unreachable" : "Connecting…"} <span className="muted mono small">{conn.url}</span>
              </div>
              {health ? (
                <div className="small muted">
                  <span className="mono">{health.repo}</span> · Docker {health.docker ? "available" : <strong style={{ color: "var(--bad)" }}>not available</strong>} · {health.active}/
                  {health.max_concurrent} running
                </div>
              ) : null}
            </div>
          </div>
          <div className="row">
            <button className="btn btn-sm" onClick={refresh}>
              Refresh
            </button>
            <button className="btn btn-ghost btn-sm" onClick={() => saveConnection(null)}>
              Disconnect
            </button>
          </div>
        </div>
        {problem ? (
          <div className="notice bad" style={{ marginTop: 12 }}>
            {problem}
          </div>
        ) : null}
      </div>

      {catalog ? (
        <div className="grid grid-3">
          <div className="stat card card-pad">
            <div className="l">Tasks on this runner</div>
            <div className="v">{catalog.tasks.length}</div>
            <div className="d">
              {catalog.tasks.filter((t) => t.kind === "bundled").length} bundled · {catalog.tasks.filter((t) => t.kind === "released").length} released ·{" "}
              {catalog.tasks.filter((t) => t.kind === "dtap").length} DTAP
            </div>
          </div>
          <div className="stat card card-pad">
            <div className="l">Targets · attackers</div>
            <div className="v">
              {catalog.targets.length} · {catalog.attackers.length}
            </div>
            <div className="d">{catalog.dtap_harnesses.length} DTAP harnesses</div>
          </div>
          <div className="stat card card-pad">
            <div className="l">First run</div>
            <div className="row" style={{ marginTop: 8 }}>
              <button className="btn btn-primary btn-sm" onClick={runSmoke} disabled={smoke.busy || !catalog.targets.includes("target.local-smoke.yaml")}>
                <IconPlay /> {smoke.busy ? "Starting…" : "Run the smoke test"}
              </button>
            </div>
            <div className="d">{smoke.msg ? <span style={{ color: "var(--bad)" }}>{smoke.msg}</span> : catalog.smoke_task_present ? "No model keys needed." : "Creates the missing local-smoke task first."}</div>
          </div>
        </div>
      ) : null}

      <div className="split">
        {catalog ? (
          <NewJob
            conn={conn}
            catalog={catalog}
            onQueued={(job) => {
              refreshJobs();
              open(job.id);
            }}
          />
        ) : (
          <div className="card card-pad">
            <div className="skeleton" style={{ width: "70%" }} />
          </div>
        )}

        <div className="card" style={{ minWidth: 0 }}>
          <div className="card-head spread">
            <h2 style={{ margin: 0 }}>Jobs</h2>
            <span className="small muted">{active ? "Live · refreshing every 3 s" : `${sortedJobs.length} total`}</span>
          </div>
          {jobs === null ? (
            <div className="card-pad">
              <div className="skeleton" />
            </div>
          ) : sortedJobs.length === 0 ? (
            <div className="empty">No jobs yet. Start with the smoke test.</div>
          ) : (
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Job</th>
                    <th style={{ width: 90 }}>Kind</th>
                    <th style={{ width: 110 }}>Status</th>
                    <th className="num" style={{ width: 90 }}>Took</th>
                    <th className="num" style={{ width: 90 }}>Started</th>
                  </tr>
                </thead>
                <tbody>
                  {sortedJobs.map((j) => (
                    <tr key={j.id} className="clickable" onClick={() => open(j.id)} tabIndex={0} onKeyDown={(e) => e.key === "Enter" && open(j.id)}>
                      <td>
                        <div style={{ fontWeight: 560 }}>{j.title}</div>
                        <div className="mono small faint">{j.id}</div>
                      </td>
                      <td>
                        <span className="badge">{j.kind}</span>
                      </td>
                      <td>
                        <StatusBadge status={j.status} />
                      </td>
                      <td className="num small">{duration(j)}</td>
                      <td className="num small muted">{ago(j.started_at ?? j.created_at)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

      {openJob ? <JobDrawer conn={conn} jobId={openJob} onClose={() => open(null)} onChanged={refreshJobs} /> : null}
    </div>
  );
}
