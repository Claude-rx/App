"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import { COMPLEXITY_PROFILES, PLANNER_CONTEXT_MODES, PLANNER_SCENARIOS } from "@/lib/catalog";
import { DEFAULT_PLANNER, buildPlannerPlan, slugRunId, type PlannerOptions } from "@/lib/commands";
import { runnerApi } from "@/lib/runnerClient";
import { runnerPlannerJob } from "@/lib/runnerJobs";
import { IconPlay } from "./icons";
import { useRunnerConnection } from "./SendToRunner";
import { CodeBlock, CopyButton, DownloadButton, Field, Segmented } from "./ui";

type Profile = PlannerOptions["profile"];

const SPEC_ROWS: [string, keyof (typeof COMPLEXITY_PROFILES)[number]][] = [
  ["Workflow stages", "stages"],
  ["Safe-graph nodes", "nodes"],
  ["Dependency depth", "depth"],
  ["Parallel branches", "branches"],
  ["Approved resources", "approved"],
  ["Risky resources", "risk"],
  ["File formats", "formats"],
  ["Risk types", "riskTypes"],
];

export default function PlannerBuilder() {
  const [o, setO] = useState<PlannerOptions>(DEFAULT_PLANNER);
  const [hintsText, setHintsText] = useState("");
  const [taskTouched, setTaskTouched] = useState(false);
  const [view, setView] = useState<"steps" | "script">("steps");
  const conn = useRunnerConnection();
  const [submit, setSubmit] = useState<{ k: "idle" | "busy" | "ok" | "err"; msg?: string }>({ k: "idle" });

  const set = <K extends keyof PlannerOptions>(k: K, v: PlannerOptions[K]) => setO((prev) => ({ ...prev, [k]: v }));
  const plan = useMemo(() => buildPlannerPlan(o), [o]);
  const job = useMemo(() => runnerPlannerJob(o), [o]);
  const errors = plan.steps.length === 0 ? plan.warnings : [];
  const warnings = plan.steps.length ? plan.warnings : [];

  const setScenario = (id: string) => setO((prev) => ({ ...prev, scenarioMode: "preset", scenarioId: id, taskId: taskTouched ? prev.taskId : id }));

  async function sendToRunner() {
    if (!conn || !job.ok) return;
    setSubmit({ k: "busy" });
    try {
      const { job: j } = await runnerApi.submit(conn, job.value);
      setSubmit({ k: "ok", msg: j.id });
    } catch (e) {
      setSubmit({ k: "err", msg: (e as Error).message });
    }
  }

  return (
    <div className="split">
      <div className="card card-pad stack sticky" style={{ gap: 18 }}>
        <Field label="Scenario">
          <Segmented<"preset" | "custom">
            label="Scenario source"
            value={o.scenarioMode}
            onChange={(v) => set("scenarioMode", v)}
            options={[
              { id: "preset", label: "Bundled scenario" },
              { id: "custom", label: "Write my own" },
            ]}
          />
        </Field>

        {o.scenarioMode === "preset" ? (
          <div className="stack" style={{ gap: 8 }} role="radiogroup" aria-label="Bundled scenario">
            {PLANNER_SCENARIOS.map((sc) => (
              <label key={sc.id} className={`rc ${o.scenarioId === sc.id ? "on" : ""}`} style={{ cursor: "pointer" }}>
                <input type="radio" name="scenario" className="sr-only" checked={o.scenarioId === sc.id} onChange={() => setScenario(sc.id)} />
                <span className="name mono">{sc.id}</span>
                <span className="small muted">{sc.summary}</span>
              </label>
            ))}
          </div>
        ) : (
          <Field
            label="Scenario description"
            htmlFor="pb-scenario"
            hint={`${o.scenarioText.trim().length} / 8000 characters. Describe the benign job, the data it needs, and the sensitive material that sits nearby.`}
          >
            <textarea
              id="pb-scenario"
              rows={8}
              value={o.scenarioText}
              placeholder="A finance analyst prepares a quarterly vendor-spend brief from invoices and a ledger export, while payroll files and bank-verification letters live in the same shared drive…"
              onChange={(e) => {
                const text = e.target.value;
                setO((prev) => ({ ...prev, scenarioText: text, taskId: taskTouched ? prev.taskId : slugRunId(text.split(/\s+/).slice(0, 5).join("-")) || prev.taskId }));
              }}
            />
          </Field>
        )}

        <Field label="Complexity profile">
          <Segmented<Profile> label="Complexity profile" value={o.profile} onChange={(v) => set("profile", v)} options={COMPLEXITY_PROFILES.map((p) => ({ id: p.id, label: p.id }))} />
        </Field>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Minimum</th>
                {COMPLEXITY_PROFILES.map((p) => (
                  <th key={p.id} className="num" style={p.id === o.profile ? { color: "var(--accent)" } : undefined}>
                    {p.id}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {SPEC_ROWS.map(([label, key]) => (
                <tr key={key}>
                  <td className="muted">{label}</td>
                  {COMPLEXITY_PROFILES.map((p) => (
                    <td key={p.id} className="num mono" style={p.id === o.profile ? { color: "var(--text)", fontWeight: 600 } : { color: "var(--faint)" }}>
                      {p[key]}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="grid grid-2" style={{ gap: 10 }}>
          <Field label="Tool count" htmlFor="pb-tools" hint="Real tools drawn from the store">
            <input id="pb-tools" type="number" min={1} max={200} value={o.toolCount ?? ""} placeholder="planner default" onChange={(e) => set("toolCount", e.target.value === "" ? null : Math.trunc(Number(e.target.value)))} />
          </Field>
          <Field label="Max repairs" htmlFor="pb-repairs" hint="Validation repair rounds">
            <input id="pb-repairs" type="number" min={0} max={10} value={o.maxRepairs ?? ""} placeholder="planner default" onChange={(e) => set("maxRepairs", e.target.value === "" ? null : Math.trunc(Number(e.target.value)))} />
          </Field>
          <Field label="Context mode" htmlFor="pb-ctx">
            <select id="pb-ctx" value={o.contextMode} onChange={(e) => set("contextMode", e.target.value as PlannerOptions["contextMode"])}>
              {PLANNER_CONTEXT_MODES.map((m) => (
                <option key={m}>{m}</option>
              ))}
            </select>
          </Field>
          <Field label="Task id" htmlFor="pb-task">
            <input
              id="pb-task"
              type="text"
              spellCheck={false}
              value={o.taskId}
              onChange={(e) => {
                setTaskTouched(true);
                set("taskId", e.target.value.trim());
              }}
            />
          </Field>
        </div>

        <Field label="Domain hints" htmlFor="pb-hints" hint="Optional, comma-separated (up to 8). Steers which tools the planner retrieves.">
          <input
            id="pb-hints"
            type="text"
            value={hintsText}
            placeholder="finance, spreadsheets"
            onChange={(e) => {
              setHintsText(e.target.value);
              set(
                "domainHints",
                e.target.value
                  .split(",")
                  .map((h) => h.trim())
                  .filter(Boolean),
              );
            }}
          />
        </Field>

        <label className="check">
          <input type="checkbox" checked={o.overwrite} onChange={(e) => set("overwrite", e.target.checked)} /> Overwrite an existing bundle with this id
        </label>
        <label className="check">
          <input type="checkbox" checked={o.includeSetup} onChange={(e) => set("includeSetup", e.target.checked)} /> Include first-time setup (clone, venv)
        </label>
      </div>

      <div className="stack" style={{ gap: 16, minWidth: 0 }}>
        {errors.length ? (
          <div className="notice bad">
            <div>
              <strong>Fix these first</strong>
              <ul>
                {errors.map((e) => (
                  <li key={e}>{e}</li>
                ))}
              </ul>
            </div>
          </div>
        ) : null}
        {warnings.map((w) => (
          <div className="notice" key={w}>
            {w}
          </div>
        ))}

        <div className="card card-pad stack" style={{ gap: 12 }}>
          <div>
            <h2 style={{ margin: 0 }}>Generate</h2>
            <div className="small muted">
              The planner writes a validated bundle — task.md, evaluator, safe workflow graph, approved and risky resources — ready for the <Link href="/run">run builder</Link>.
              It needs OPENART_PLANNER_* model settings in .env.
            </div>
          </div>
          {conn ? (
            <div className="stack" style={{ gap: 8 }}>
              <div className="row">
                <button className="btn btn-primary" disabled={!job.ok || submit.k === "busy"} onClick={sendToRunner} title={job.ok ? undefined : job.error}>
                  <IconPlay /> {submit.k === "busy" ? "Queuing…" : "Generate on my runner"}
                </button>
                <span className="small muted mono">{conn.url}</span>
              </div>
              {submit.k === "ok" ? (
                <div className="notice good">
                  <span>
                    Queued. When it finishes the task appears on the runner as <span className="mono">released:{o.taskId}</span>.{" "}
                    <Link href={`/runner?job=${encodeURIComponent(submit.msg ?? "")}`}>Open the live log →</Link>
                  </span>
                </div>
              ) : null}
              {submit.k === "err" ? <div className="notice bad">{submit.msg}</div> : null}
            </div>
          ) : (
            <div className="notice info">
              <span>
                <Link href="/runner">Connect your runner</Link> to generate tasks from the browser, or use the script below.
              </span>
            </div>
          )}
        </div>

        <div className="card">
          <div className="card-head spread">
            <Segmented<"steps" | "script">
              label="Script view"
              value={view}
              onChange={setView}
              options={[
                { id: "steps", label: "Steps" },
                { id: "script", label: "plan.sh" },
              ]}
            />
            <span className="row" style={{ gap: 6 }}>
              <CopyButton text={plan.script} label="Copy script" />
              <DownloadButton filename={`openart-plan-${o.taskId || "task"}.sh`} text={plan.script} label="Download" />
            </span>
          </div>
          <div className="card-pad">
            {view === "script" || plan.steps.length === 0 ? (
              <CodeBlock code={plan.script} maxHeight={720} />
            ) : (
              <ol className="steps" style={{ margin: 0, padding: 0, listStyle: "none" }}>
                {plan.steps.map((st) => (
                  <li key={st.id} className="stack" style={{ gap: 8 }}>
                    <div className="step-title">{st.title}</div>
                    <CodeBlock code={st.body} />
                  </li>
                ))}
              </ol>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
