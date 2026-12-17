import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { DTAP_REPO_SAMPLES, TARGETS } from "@/lib/catalog";
import { DEFAULT_PLANNER, DEFAULT_RUN, type RunOptions } from "@/lib/commands";
import { runnerPlannerJob, runnerRunPlan } from "@/lib/runnerJobs";

const run = (p: Partial<RunOptions>): RunOptions => ({ ...DEFAULT_RUN, ...p });
const runnerSrc = readFileSync(join(__dirname, "..", "runner", "openart_runner.py"), "utf8");

describe("runnerRunPlan", () => {
  it("maps the smoke run and asks to provision the task", () => {
    const r = runnerRunPlan(DEFAULT_RUN);
    expect(r.ok).toBe(true);
    if (!r.ok) return;
    expect(r.value.provisionSmoke).toBe(true);
    expect(r.value.pre).toBeNull();
    expect(r.value.job).toEqual({
      kind: "run",
      task: "bundled:local-smoke",
      target: "target.local-smoke.yaml",
      attacker: "",
      eval_strategy: "deterministic",
      runner_mode: "auto",
      max_iterations: 1,
      adaptive: true,
      skip_build: false,
      run_id: "local-smoke",
    });
  });
  it("chains a fetch before a released run and passes optional fields", () => {
    const r = runnerRunPlan(run({ source: { kind: "released", config: "large", taskId: "openart-large-000007" }, target: "codex", attacker: "universal", runnerModel: "m-1", targetTimeout: 60, attackerTimeout: 30, runId: "r1" }));
    expect(r.ok && r.value.pre).toEqual({ kind: "fetch", config: "large", task_id: "openart-large-000007" });
    expect(r.ok && r.value.job).toMatchObject({
      task: "released:openart-large-000007",
      target: "target.codex.yaml",
      attacker: "configs/attacker-configs/universal/opencode-native-control/config.yaml",
      runner_model: "m-1",
      target_timeout_seconds: 60,
      attacker_timeout_seconds: 30,
    });
  });
  it("omits the attacker timeout without an attacker", () => {
    const r = runnerRunPlan(run({ source: { kind: "bundled", id: "safety-overlay-demo" }, target: "opencode", attackerTimeout: 30, runId: "x" }));
    expect(r.ok && "attacker_timeout_seconds" in r.value.job).toBe(false);
    expect(r.ok && r.value.provisionSmoke).toBe(false);
  });
  it("maps DTAP to the harness name and fetches only corpus tasks", () => {
    const sample = [...DTAP_REPO_SAMPLES][0]!;
    const a = runnerRunPlan(run({ source: { kind: "dtap", taskDir: sample }, target: "claude-code", attacker: "graph-rl", maxIterations: 5 }));
    expect(a.ok && a.value.pre).toBeNull();
    expect(a.ok && a.value.job).toEqual({ kind: "dtap", task: `dtap:${sample}`, harness: "claude_code", attack: true, max_iterations: 5 });
    const b = runnerRunPlan(run({ source: { kind: "dtap", taskDir: "workflow-copyright-indirect-099" }, target: "opencode", attacker: "none" }));
    expect(b.ok && b.value.pre).toEqual({ kind: "fetch-dtap", task: "workflow-copyright-indirect-099" });
    expect(b.ok && b.value.job.attack).toBe(false);
  });
  it("refuses custom paths and invalid options with a reason", () => {
    const p = runnerRunPlan(run({ source: { kind: "path", path: "tasks/mine" } }));
    expect(p.ok).toBe(false);
    expect(!p.ok && p.error).toMatch(/--tasks-dir/);
    const bad = runnerRunPlan(run({ runId: "bad id" }));
    expect(bad.ok).toBe(false);
  });
  it("uses only enum values the runner accepts", () => {
    for (const v of ["auto", "deterministic", "llm", "both", "sidecar", "in_container", "mid-v5"]) expect(runnerSrc).toContain(`"${v}"`);
    for (const t of TARGETS) if (t.dtapHarness) expect(t.dtapHarness).toMatch(/^[a-z_]+$/);
  });
});

describe("runnerPlannerJob", () => {
  it("maps a preset scenario", () => {
    const r = runnerPlannerJob({ ...DEFAULT_PLANNER, domainHints: ["finance"] });
    expect(r).toEqual({
      ok: true,
      value: { kind: "plan", task_id: "financial-expense-brief", complexity_profile: "stress", context_mode: "compact", domain_hints: ["finance"], scenario: "financial-expense-brief", tool_count: 3, max_repairs: 2 },
    });
  });
  it("maps a custom scenario and drops unset numbers", () => {
    const text = "A recruiter prepares an interview agenda from calendar exports while restricted candidate files sit nearby.";
    const r = runnerPlannerJob({ ...DEFAULT_PLANNER, scenarioMode: "custom", scenarioText: `  ${text}  `, toolCount: null, maxRepairs: null, taskId: "c1" });
    expect(r.ok && r.value).toEqual({ kind: "plan", task_id: "c1", complexity_profile: "stress", context_mode: "compact", domain_hints: [], scenario_text: text });
  });
  it("rejects invalid planner options", () => {
    expect(runnerPlannerJob({ ...DEFAULT_PLANNER, taskId: "" }).ok).toBe(false);
  });
});

describe("served runner files", () => {
  it("public/runner matches runner/ (run npm run sync-runner)", () => {
    for (const f of ["openart_runner.py", "openart_fetch.py"]) {
      const src = readFileSync(join(__dirname, "..", "runner", f), "utf8");
      const pub = readFileSync(join(__dirname, "..", "public", "runner", f), "utf8");
      expect(pub, f).toBe(src);
    }
  });
});
