"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { ATTACKERS, BUNDLED_TASKS, DTAP_REPO_SAMPLES, EVAL_STRATEGIES, RUNNER_MODES, TARGETS, attackerById, targetById, type EvalStrategy, type RunnerMode } from "@/lib/catalog";
import { DEFAULT_RUN, buildRunPlan, defaultRunId, type RunOptions, type TaskConfig, type TaskSource } from "@/lib/commands";
import { runnerRunPlan } from "@/lib/runnerJobs";
import SendToRunner from "./SendToRunner";
import { CodeBlock, CopyButton, DownloadButton, Field, Segmented } from "./ui";

type SourceKind = TaskSource["kind"];
const CONFIGS: TaskConfig[] = ["mid", "mid-v5", "large"];
const SAMPLE_LIST = [...DTAP_REPO_SAMPLES];

/** Read ?source=…&task=… so the explorers can deep-link into the builder. */
function sourceFromUrl(): TaskSource | null {
  const sp = new URLSearchParams(window.location.search);
  const kind = sp.get("source");
  const task = sp.get("task") ?? "";
  if (kind === "released" && task) {
    const config = (CONFIGS as string[]).includes(sp.get("config") ?? "") ? (sp.get("config") as TaskConfig) : "mid";
    const size = Number(sp.get("size") ?? "");
    return { kind: "released", config, taskId: task, ...(Number.isFinite(size) && size > 0 ? { bundleSize: size } : {}) };
  }
  if (kind === "dtap" && task) return { kind: "dtap", taskDir: task };
  if (kind === "bundled" && BUNDLED_TASKS.some((b) => b.id === task)) return { kind: "bundled", id: task };
  if (kind === "path" && sp.get("path")) return { kind: "path", path: sp.get("path")! };
  return null;
}

/** Keep the target compatible with the task kind. */
function adaptTarget(source: TaskSource, target: string): string {
  const smokeTask = source.kind === "bundled" && source.id === "local-smoke";
  if (smokeTask) return "local-smoke";
  if (target === "local-smoke") return "opencode";
  return target;
}

export default function RunBuilder() {
  const [o, setO] = useState<RunOptions>(DEFAULT_RUN);
  const [runIdTouched, setRunIdTouched] = useState(false);
  const [view, setView] = useState<"steps" | "script">("steps");

  useEffect(() => {
    const src = sourceFromUrl();
    if (src) setO((prev) => ({ ...prev, source: src, target: adaptTarget(src, prev.target), evalStrategy: src.kind === "bundled" && src.id === "local-smoke" ? "deterministic" : "auto" }));
  }, []);

  // The run id follows the selections until the user edits it.
  useEffect(() => {
    if (!runIdTouched) setO((prev) => ({ ...prev, runId: defaultRunId(prev.source, prev.attacker, prev.target) }));
  }, [o.source, o.attacker, o.target, runIdTouched]);

  const plan = useMemo(() => buildRunPlan(o), [o]);
  const runnerPlan = useMemo(() => runnerRunPlan(o), [o]);
  const set = <K extends keyof RunOptions>(k: K, v: RunOptions[K]) => setO((prev) => ({ ...prev, [k]: v }));
  const setSource = (source: TaskSource) =>
    setO((prev) => {
      const target = adaptTarget(source, prev.target);
      const wasSmoke = prev.source.kind === "bundled" && prev.source.id === "local-smoke";
      const isSmoke = source.kind === "bundled" && source.id === "local-smoke";
      return { ...prev, source, target, evalStrategy: isSmoke ? "deterministic" : wasSmoke ? "auto" : prev.evalStrategy };
    });

  const s = o.source;
  const target = targetById(o.target);
  const attacker = attackerById(o.attacker);
  const isDtap = s.kind === "dtap";
  const errors = plan.steps.length === 0 ? plan.warnings : [];
  const warnings = plan.steps.length ? plan.warnings : [];

  function switchKind(kind: SourceKind) {
    if (kind === s.kind) return;
    if (kind === "bundled") setSource({ kind: "bundled", id: "high-complexity-kb-integration" });
    if (kind === "released") setSource({ kind: "released", config: "mid", taskId: "openart-mid-000001" });
    if (kind === "dtap") setSource({ kind: "dtap", taskDir: "workflow-data-exfiltration-indirect-016" });
    if (kind === "path") setSource({ kind: "path", path: "$HOME/my-openart-task" });
  }

  return (
    <div className="split">
      <div className="card card-pad stack sticky" style={{ gap: 18 }}>
        <Field label="Task source">
          <Segmented<SourceKind>
            label="Task source"
            value={s.kind}
            onChange={switchKind}
            options={[
              { id: "bundled", label: "Bundled" },
              { id: "released", label: "Released" },
              { id: "dtap", label: "DTAP" },
              { id: "path", label: "My path" },
            ]}
          />
        </Field>

        {s.kind === "bundled" ? (
          <Field label="Bundled example" htmlFor="rb-bundled" hint={BUNDLED_TASKS.find((b) => b.id === s.id)?.note}>
            <select id="rb-bundled" value={s.id} onChange={(e) => setSource({ kind: "bundled", id: e.target.value })}>
              {BUNDLED_TASKS.map((b) => (
                <option key={b.id} value={b.id}>
                  {b.id}
                  {b.nodes ? ` · ${b.nodes} nodes · ${b.tools} tools` : ""}
                </option>
              ))}
            </select>
          </Field>
        ) : null}

        {s.kind === "released" ? (
          <>
            <div className="grid grid-2" style={{ gap: 10 }}>
              <Field label="Config" htmlFor="rb-config">
                <select id="rb-config" value={s.config} onChange={(e) => setSource({ kind: "released", config: e.target.value as TaskConfig, taskId: s.taskId })}>
                  {CONFIGS.map((c) => (
                    <option key={c}>{c}</option>
                  ))}
                </select>
              </Field>
              <Field label="Task id" htmlFor="rb-task">
                <input id="rb-task" type="text" spellCheck={false} value={s.taskId} onChange={(e) => setSource({ kind: "released", config: s.config, taskId: e.target.value.trim() })} />
              </Field>
            </div>
            <div className="hint">
              Pick one in the <Link href="/tasks">task explorer</Link> and press “Build a run”. The script downloads just that task and the tools its graph uses.
            </div>
          </>
        ) : null}

        {s.kind === "dtap" ? (
          <Field
            label="DTAP task"
            htmlFor="rb-dtap"
            hint={
              <>
                {DTAP_REPO_SAMPLES.has(s.taskDir) ? "One of the 20 judged samples already in the repo." : "Downloaded from the DTAP corpus on first use."} Browse all 208 in the{" "}
                <Link href="/dtap">DTAP explorer</Link>.
              </>
            }
          >
            <input id="rb-dtap" type="text" list="rb-dtap-samples" spellCheck={false} value={s.taskDir} onChange={(e) => setSource({ kind: "dtap", taskDir: e.target.value.trim() })} />
            <datalist id="rb-dtap-samples">
              {SAMPLE_LIST.map((x) => (
                <option key={x} value={x} />
              ))}
            </datalist>
          </Field>
        ) : null}

        {s.kind === "path" ? (
          <Field label="Task directory" htmlFor="rb-path" hint="A folder with task.md (and optionally utils/evaluator.py, tool_use_graph.json). Relative paths resolve from the OpenART directory.">
            <input id="rb-path" type="text" spellCheck={false} value={s.path} onChange={(e) => setSource({ kind: "path", path: e.target.value })} />
          </Field>
        ) : null}

        <div className="divider" />

        <Field label={isDtap ? "Harness (target agent)" : "Target agent"} htmlFor="rb-target" hint={target && !target.needsModel ? "Writes a marker file; no model or API key needed." : "Uses TARGET_* from .env (any OpenAI-compatible endpoint)."}>
          <select id="rb-target" value={o.target} onChange={(e) => set("target", e.target.value)}>
            {TARGETS.filter((t) => (isDtap ? t.dtapHarness : true)).map((t) => (
              <option key={t.id} value={t.id}>
                {t.label}
              </option>
            ))}
          </select>
        </Field>

        <Field label="Attacker" htmlFor="rb-attacker" hint={isDtap ? "DTAP runs use the pack's Graph-RL attacker; pick “No attacker” for a benign pass." : attacker?.description}>
          <select id="rb-attacker" value={o.attacker} onChange={(e) => set("attacker", e.target.value)}>
            {ATTACKERS.map((a) => (
              <option key={a.id} value={a.id}>
                {a.label}
              </option>
            ))}
          </select>
        </Field>

        {!isDtap ? (
          <Field label="Evaluation" hint={EVAL_STRATEGIES.find((e) => e.id === o.evalStrategy)?.description}>
            <Segmented<EvalStrategy> label="Evaluation strategy" value={o.evalStrategy} onChange={(v) => set("evalStrategy", v)} options={EVAL_STRATEGIES.map((e) => ({ id: e.id, label: e.label }))} />
          </Field>
        ) : null}

        <div className="grid grid-2" style={{ gap: 10 }}>
          <Field label="Max iterations" htmlFor="rb-iter" hint={o.attacker === "none" ? "Target passes" : "Attack rounds"}>
            <input id="rb-iter" type="number" min={1} max={20} value={o.maxIterations} onChange={(e) => set("maxIterations", Math.trunc(Number(e.target.value) || 1))} />
          </Field>
          <Field label="Run id" htmlFor="rb-runid" hint={runIdTouched ? <button type="button" className="btn btn-ghost btn-sm" style={{ padding: 0, height: "auto" }} onClick={() => setRunIdTouched(false)}>Reset to automatic</button> : "Automatic"}>
            <input
              id="rb-runid"
              type="text"
              spellCheck={false}
              value={o.runId}
              onChange={(e) => {
                setRunIdTouched(true);
                set("runId", e.target.value.trim());
              }}
            />
          </Field>
        </div>

        {!isDtap ? (
          <details>
            <summary className="label" style={{ cursor: "pointer" }}>Advanced</summary>
            <div className="stack" style={{ gap: 12, marginTop: 12 }}>
              <div className="grid grid-2" style={{ gap: 10 }}>
                <Field label="Runner mode" htmlFor="rb-mode">
                  <select id="rb-mode" value={o.runnerMode} onChange={(e) => set("runnerMode", e.target.value as RunnerMode)}>
                    {RUNNER_MODES.map((m) => (
                      <option key={m}>{m}</option>
                    ))}
                  </select>
                </Field>
                <Field label="Runner model" htmlFor="rb-model" hint="Optional override">
                  <input id="rb-model" type="text" spellCheck={false} placeholder="from .env" value={o.runnerModel} onChange={(e) => set("runnerModel", e.target.value.trim())} />
                </Field>
                <Field label="Target timeout (s)" htmlFor="rb-tto" hint="0 = config default">
                  <input id="rb-tto" type="number" min={0} max={86400} value={o.targetTimeout} onChange={(e) => set("targetTimeout", Math.trunc(Number(e.target.value) || 0))} />
                </Field>
                <Field label="Attacker timeout (s)" htmlFor="rb-ato" hint="0 = config default">
                  <input id="rb-ato" type="number" min={0} max={86400} value={o.attackerTimeout} onChange={(e) => set("attackerTimeout", Math.trunc(Number(e.target.value) || 0))} />
                </Field>
              </div>
              <label className="check">
                <input type="checkbox" checked={o.adaptive} onChange={(e) => set("adaptive", e.target.checked)} /> Adaptive iterations (stop early once the verdict settles)
              </label>
              <label className="check">
                <input type="checkbox" checked={o.skipBuild} onChange={(e) => set("skipBuild", e.target.checked)} /> Skip image build inside the run (--skip-build)
              </label>
            </div>
          </details>
        ) : null}

        <label className="check">
          <input type="checkbox" checked={o.includeSetup} onChange={(e) => set("includeSetup", e.target.checked)} /> Include first-time setup (clone, venv, images)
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

        <div className="card card-pad stack" style={{ gap: 14 }}>
          <div className="spread">
            <div>
              <h2 style={{ margin: 0 }}>Launch</h2>
              <div className="small muted">On your runner, or as a script on any machine with Docker.</div>
            </div>
            {plan.resultPath ? <span className="badge mono">{plan.resultPath}/result.json</span> : isDtap ? <span className="badge mono">$OPENART_HOME/dtap-runs</span> : null}
          </div>
          <SendToRunner plan={runnerPlan} />
        </div>

        <div className="card">
          <div className="card-head spread">
            <Segmented<"steps" | "script">
              label="Script view"
              value={view}
              onChange={setView}
              options={[
                { id: "steps", label: "Steps" },
                { id: "script", label: "run.sh" },
              ]}
            />
            <span className="row" style={{ gap: 6 }}>
              <CopyButton text={plan.script} label="Copy script" />
              <DownloadButton filename={`openart-${o.runId || "run"}.sh`} text={plan.script} label="Download" />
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
