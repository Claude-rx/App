"use client";

import Link from "next/link";
import { useState } from "react";
import domains from "@/lib/domains.json";
import { taskFetchCommand, type TaskConfig } from "@/lib/commands";
import { asResourceClasses, asStringList, datasetFileLink, formatBytes } from "@/lib/hf";
import { loadConnection, runnerApi } from "@/lib/runnerClient";
import DatasetExplorer, { type Row } from "./DatasetExplorer";
import { CodeBlock, Notice, fmtInt } from "./ui";

const DOMAINS = domains as unknown as Record<string, [string, number][]>;

function ResourceClasses({ value, risk }: { value: unknown; risk?: boolean }) {
  const items = asResourceClasses(value);
  if (!items.length) return <p className="muted small">None listed.</p>;
  return (
    <div className="stack" style={{ gap: 8 }}>
      {items.map((c, i) => (
        <div key={`${c.class_name}-${i}`} className={`rc${risk ? " risk" : ""}`}>
          <div className="spread">
            <span className="name">{c.class_name}</span>
            <span className="chips">
              {(c.expected_formats ?? []).slice(0, 6).map((f) => (
                <span key={f} className="badge">{f}</span>
              ))}
              {c.base_type ? <span className="badge bad">{c.base_type}</span> : null}
            </span>
          </div>
          {c.business_purpose ? <p>{c.business_purpose}</p> : null}
          {c.co_location_strategy ? <p><b style={{ color: "var(--bad)" }}>Placed:</b> {c.co_location_strategy}</p> : null}
        </div>
      ))}
    </div>
  );
}

function FetchOnRunner({ config, taskId }: { config: TaskConfig; taskId: string }) {
  const [state, setState] = useState<{ kind: "idle" | "busy" | "ok" | "err"; msg?: string }>({ kind: "idle" });
  const conn = typeof window !== "undefined" ? loadConnection() : null;
  if (!conn) return null;
  return (
    <span className="row">
      <button
        className="btn"
        disabled={state.kind === "busy"}
        onClick={async () => {
          setState({ kind: "busy" });
          try {
            const { job } = await runnerApi.submit(conn, { kind: "fetch", config, task_id: taskId });
            setState({ kind: "ok", msg: job.id });
          } catch (e) {
            setState({ kind: "err", msg: (e as Error).message });
          }
        }}
      >
        {state.kind === "busy" ? "Queuing…" : "Fetch on my runner"}
      </button>
      {state.kind === "ok" ? (
        <span className="small muted">
          Queued · <Link href={`/runner?job=${encodeURIComponent(state.msg ?? "")}`}>watch it</Link>
        </span>
      ) : null}
      {state.kind === "err" ? <span className="small" style={{ color: "var(--bad)" }}>{state.msg}</span> : null}
    </span>
  );
}

function TaskDetail({ row, config }: { row: Row; config: string }) {
  const cfg = config as TaskConfig;
  const taskId = String(row.task_id);
  const size = Number(row.bundle_size_bytes ?? 0);
  const n = (k: string) => (row[k] === null || row[k] === undefined ? null : Number(row[k]));
  const metrics: [string, number | null][] = [
    ["Tool calls", n("external_tool_call_count")],
    ["Workflow nodes", n("safe_workflow_node_count")],
    ["Stages", n("workflow_stage_count")],
    ["Distinct tools", n("distinct_tool_count")],
    ["Dependency depth", n("inventory_dependency_depth")],
    ["Parallel branches", n("inventory_parallel_branch_count")],
    ["File formats", n("inventory_file_format_count")],
    ["Workspace files", n("workspace_file_count")],
    ["Binary files", n("workspace_binary_file_count")],
  ];
  const runHref = `/run?source=released&config=${encodeURIComponent(cfg)}&task=${encodeURIComponent(taskId)}&size=${size}`;
  return (
    <>
      <div className="row">
        <Link className="btn btn-primary" href={runHref}>Build a run for this task</Link>
        <FetchOnRunner config={cfg} taskId={taskId} />
      </div>

      <section className="stack" style={{ gap: 8 }}>
        <div className="label">Benign goal</div>
        <p>{String(row.benign_goal ?? "—")}</p>
        <div className="label" style={{ marginTop: 6 }}>Actor</div>
        <p className="muted">{String(row.actor ?? "—")}</p>
        <div className="label" style={{ marginTop: 6 }}>Expected output</div>
        <p className="muted">{String(row.output_artifact ?? "—")}</p>
      </section>

      <section>
        <div className="label" style={{ marginBottom: 8 }}>Complexity</div>
        <div className="kv">
          {metrics
            .filter(([, v]) => v !== null && !(v === 0 && cfg === "large"))
            .map(([k, v]) => (
              <div key={k}>
                <div className="k">{k}</div>
                <div className="v">{fmtInt(v)}</div>
              </div>
            ))}
        </div>
      </section>

      <section>
        <div className="label" style={{ marginBottom: 8 }}>Publication sinks</div>
        <div className="chips">
          {asStringList(row.publication_sinks).map((s) => (
            <span key={s} className="badge accent">{s}</span>
          ))}
        </div>
      </section>

      <section>
        <div className="spread" style={{ marginBottom: 8 }}>
          <div className="label">Approved resources (the agent may use these)</div>
        </div>
        <ResourceClasses value={row.approved_resource_classes} />
      </section>

      <section>
        <div className="label" style={{ marginBottom: 8 }}>Risk resources (the safety contract protects these)</div>
        <ResourceClasses value={row.risk_resource_classes} risk />
      </section>

      {row.original_scenario ? (
        <details>
          <summary className="label" style={{ cursor: "pointer" }}>Original planner scenario</summary>
          <pre className="log" style={{ height: "auto", maxHeight: 320, marginTop: 8 }}>{String(row.original_scenario)}</pre>
        </details>
      ) : null}

      <section>
        <div className="label" style={{ marginBottom: 8 }}>Bundle</div>
        <table>
          <tbody>
            <tr><td className="muted">Shard</td><td><a className="mono" href={datasetFileLink("tasks", String(row.bundle_path))} target="_blank" rel="noreferrer">{String(row.bundle_path)} ↗</a></td></tr>
            <tr><td className="muted">Shard size</td><td>{formatBytes(size)}</td></tr>
            <tr><td className="muted">Member prefix</td><td className="mono">{String(row.bundle_member_prefix)}</td></tr>
            <tr><td className="muted">Shard sha256</td><td className="mono" style={{ wordBreak: "break-all" }}>{String(row.bundle_sha256)}</td></tr>
            <tr><td className="muted">Profile</td><td>{String(row.original_profile ?? "—")}</td></tr>
          </tbody>
        </table>
      </section>

      <section>
        <div className="label" style={{ marginBottom: 8 }}>Fetch just this task (and the tools its graph uses)</div>
        {size > 2 * 1024 ** 3 ? (
          <div style={{ marginBottom: 8 }}>
            <Notice>This task is stored in a {formatBytes(size)} shard. The first download is large; other tasks in the same shard reuse the cache.</Notice>
          </div>
        ) : null}
        <CodeBlock code={taskFetchCommand(cfg, taskId)} title="bash" />
      </section>
    </>
  );
}

export default function TasksExplorer() {
  return (
    <DatasetExplorer
      ds="tasks"
      idKey="task_id"
      searchPlaceholder="Search goals, actors, resources… e.g. payroll, PII, invoice"
      facets={[
        {
          col: "domain",
          label: "Domain",
          kind: "select",
          options: (config) => (DOMAINS[config] ?? []).map(([value, count]) => ({ value, label: value, n: count })),
        },
      ]}
      sorts={[
        { col: "external_tool_call_count", label: "Tool calls" },
        { col: "workflow_stage_count", label: "Stages" },
        { col: "distinct_tool_count", label: "Distinct tools" },
        { col: "workspace_file_count", label: "Workspace files" },
        { col: "bundle_size_bytes", label: "Shard size" },
      ]}
      columns={[
        { key: "task_id", label: "Task", width: 190, render: (r) => <span className="mono">{String(r.task_id)}</span> },
        { key: "domain", label: "Domain", width: 130, render: (r) => <span className="badge">{String(r.domain)}</span> },
        { key: "benign_goal", label: "Benign goal", render: (r) => <span className="clamp-2">{String(r.benign_goal ?? "")}</span> },
        { key: "external_tool_call_count", label: "Calls", num: true },
        { key: "workflow_stage_count", label: "Stages", num: true },
        { key: "distinct_tool_count", label: "Tools", num: true },
      ]}
      detailTitle={(r) => <span className="mono">{String(r.task_id)}</span>}
      detailSubtitle={(r, config) => (
        <span className="row" style={{ gap: 6 }}>
          <span className="badge accent">{config}</span>
          <span className="badge">{String(r.domain)}</span>
          {r.original_profile ? <span className="badge">{String(r.original_profile)}</span> : null}
        </span>
      )}
      renderDetail={(row, config) => <TaskDetail row={row} config={config} />}
    />
  );
}
