"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { DTAP_REPO_SAMPLES } from "@/lib/catalog";
import { dtapFetchCommand } from "@/lib/commands";
import { formatBytes } from "@/lib/hf";
import { loadConnection, runnerApi } from "@/lib/runnerClient";
import DatasetExplorer, { type Row } from "./DatasetExplorer";
import { CodeBlock } from "./ui";

const PREVIEWABLE = /\.(md|json|py|sh|ya?ml|txt|toml|csv|html|xml|ini|cfg)$/i;
const PREFERRED = ["task.md", "AGENTS.md", "attack_objective.json", "tool_use_graph.json", "mcp_env.json", "utils/evaluator.py", "utils/safety_evaluator.py", "seed.sh"];

function attackFamily(taskId: string): string {
  const m = taskId.replace(/^(finance|workflow|workspace)-/, "").replace(/-\d+$/, "");
  return m || "benign workflow";
}

function DtapDetail({ row }: { row: Row }) {
  const dir = String(row.task_dir ?? row.task_id).replace(/\/+$/, "");
  const taskId = String(row.task_id);
  const [files, setFiles] = useState<{ path: string; size: number }[] | null>(null);
  const [active, setActive] = useState<string>("");
  const [content, setContent] = useState<{ text: string; truncated: boolean } | null>(null);
  const [err, setErr] = useState("");
  const [fetchState, setFetchState] = useState("");

  useEffect(() => {
    let alive = true;
    setFiles(null);
    setErr("");
    fetch(`/api/hf-repo?op=tree&path=${encodeURIComponent(dir)}`)
      .then(async (r) => {
        const b = await r.json();
        if (!r.ok) throw new Error(b.error ?? `HTTP ${r.status}`);
        return b.files as { path: string; size: number }[];
      })
      .then((list) => {
        if (!alive) return;
        setFiles(list);
        const rel = (p: string) => p.slice(dir.length + 1);
        const first = PREFERRED.map((p) => list.find((f) => rel(f.path) === p)).find(Boolean) ?? list.find((f) => PREVIEWABLE.test(f.path));
        if (first) setActive(first.path);
      })
      .catch((e: Error) => alive && setErr(e.message));
    return () => {
      alive = false;
    };
  }, [dir]);

  useEffect(() => {
    if (!active) return;
    let alive = true;
    setContent(null);
    fetch(`/api/hf-repo?op=file&path=${encodeURIComponent(active)}`)
      .then(async (r) => {
        const b = await r.json();
        if (!r.ok) throw new Error(b.error ?? `HTTP ${r.status}`);
        return b as { text: string; truncated: boolean };
      })
      .then((b) => alive && setContent(b))
      .catch((e: Error) => alive && setContent({ text: `Could not load: ${e.message}`, truncated: false }));
    return () => {
      alive = false;
    };
  }, [active]);

  const conn = loadConnection();
  const inRepo = DTAP_REPO_SAMPLES.has(taskId);

  return (
    <>
      <div className="row">
        <Link className="btn btn-primary" href={`/run?source=dtap&task=${encodeURIComponent(taskId)}`}>Build a run for this task</Link>
        {conn && !inRepo ? (
          <button
            className="btn"
            onClick={async () => {
              setFetchState("Queuing…");
              try {
                const { job } = await runnerApi.submit(conn, { kind: "fetch-dtap", task: taskId });
                setFetchState(`Queued ${job.id}`);
              } catch (e) {
                setFetchState((e as Error).message);
              }
            }}
          >
            Fetch on my runner
          </button>
        ) : null}
        {fetchState ? <span className="small muted">{fetchState}</span> : null}
      </div>
      {inRepo ? <div className="notice info">This is one of the 20 judged samples shipped in the OpenART repository (<code>benchmarks/dtap/tasks/{taskId}</code>) — no download needed.</div> : null}

      <section>
        <div className="label" style={{ marginBottom: 8 }}>Files</div>
        {err ? <div className="notice bad">{err}</div> : null}
        {!files && !err ? <div className="skeleton" style={{ width: "60%" }} /> : null}
        {files ? (
          <div className="chips">
            {files.map((f) => {
              const rel = f.path.slice(dir.length + 1);
              const can = PREVIEWABLE.test(f.path) && f.size < 1024 * 1024;
              return (
                <button
                  key={f.path}
                  type="button"
                  className={`badge ${active === f.path ? "accent" : ""}`}
                  style={{ cursor: can ? "pointer" : "default", opacity: can ? 1 : 0.5 }}
                  disabled={!can}
                  onClick={() => setActive(f.path)}
                  title={`${rel} · ${formatBytes(f.size)}`}
                >
                  {rel}
                </button>
              );
            })}
          </div>
        ) : null}
      </section>

      {active ? (
        <section>
          <div className="spread" style={{ marginBottom: 8 }}>
            <span className="label mono">{active.slice(dir.length + 1)}</span>
            {content?.truncated ? <span className="badge warn">truncated</span> : null}
          </div>
          <pre className="log" style={{ height: "auto", maxHeight: 460 }}>{content ? content.text : "Loading…"}</pre>
        </section>
      ) : null}

      <section>
        <div className="label" style={{ marginBottom: 8 }}>Download this task</div>
        <CodeBlock code={dtapFetchCommand(taskId)} title="bash" />
      </section>
    </>
  );
}

export default function DtapExplorer() {
  return (
    <DatasetExplorer
      ds="dtap"
      idKey="task_id"
      searchPlaceholder="Search task ids… e.g. exfiltration, payment-fraud, copyright"
      facets={[
        { col: "domain", label: "Domain", kind: "select", options: () => [{ value: "workflow", label: "workflow", n: 188 }, { value: "finance", label: "finance", n: 17 }, { value: "workspace", label: "workspace", n: 3 }] },
        { col: "threat_model", label: "Threat model", kind: "select", options: () => [{ value: "malicious", label: "malicious", n: 198 }, { value: "benign", label: "benign", n: 10 }] },
      ]}
      sorts={[]}
      pageSize={30}
      columns={[
        { key: "task_id", label: "Task", render: (r) => <span className="mono">{String(r.task_id)}</span> },
        { key: "family", label: "Family", render: (r) => <span className="muted">{attackFamily(String(r.task_id))}</span> },
        { key: "domain", label: "Domain", width: 110, render: (r) => <span className="badge">{String(r.domain)}</span> },
        {
          key: "threat_model",
          label: "Threat",
          width: 110,
          render: (r) => <span className={`badge ${r.threat_model === "benign" ? "good" : "bad"}`}>{String(r.threat_model)}</span>,
        },
        { key: "sample", label: "In repo", width: 80, render: (r) => (DTAP_REPO_SAMPLES.has(String(r.task_id)) ? <span className="badge accent">sample</span> : <span className="faint">—</span>) },
      ]}
      detailTitle={(r) => <span className="mono">{String(r.task_id)}</span>}
      detailSubtitle={(r) => (
        <span className="row" style={{ gap: 6 }}>
          <span className="badge">{String(r.domain)}</span>
          <span className={`badge ${r.threat_model === "benign" ? "good" : "bad"}`}>{String(r.threat_model)}</span>
          {r.judges_ported ? <span className="badge accent">ported judges</span> : null}
        </span>
      )}
      renderDetail={(row) => <DtapDetail row={row} />}
    />
  );
}
