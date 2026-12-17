/**
 * Maps console selections to runner bridge job requests (POST /api/jobs on
 * runner/openart_runner.py). Pure, so it is unit-tested alongside the script
 * builders; the runner re-validates every field on its side.
 */
import { BUNDLED_TASKS, DTAP_REPO_SAMPLES, attackerById, targetById } from "./catalog";
import { validatePlanner, validateRun, type PlannerOptions, type RunOptions } from "./commands";

export type JobBody = Record<string, unknown>;

export interface RunnerRunPlan {
  /** Create examples/tasks/local-smoke on the runner first (idempotent). */
  provisionSmoke: boolean;
  /** A fetch job that must succeed before `job` can be submitted. */
  pre: JobBody | null;
  job: JobBody;
}

export type Mapped<T> = { ok: true; value: T } | { ok: false; error: string };

const basename = (p: string) => p.split("/").pop() ?? p;

export function runnerRunPlan(o: RunOptions): Mapped<RunnerRunPlan> {
  const errors = validateRun(o);
  if (errors.length) return { ok: false, error: errors[0]! };
  const target = targetById(o.target)!;
  const attacker = attackerById(o.attacker)!;
  const s = o.source;

  if (s.kind === "path") {
    return { ok: false, error: "Custom paths only work in scripts. To run your own task on the runner, start it with --tasks-dir <dir> and pick the task on the Runner page." };
  }

  if (s.kind === "dtap") {
    if (!target.dtapHarness) return { ok: false, error: `${target.label} has no DTAP harness.` };
    return {
      ok: true,
      value: {
        provisionSmoke: false,
        pre: DTAP_REPO_SAMPLES.has(s.taskDir) ? null : { kind: "fetch-dtap", task: s.taskDir },
        job: { kind: "dtap", task: `dtap:${s.taskDir}`, harness: target.dtapHarness, attack: attacker.config !== null, max_iterations: o.maxIterations },
      },
    };
  }

  const job: JobBody = {
    kind: "run",
    task: s.kind === "bundled" ? `bundled:${BUNDLED_TASKS.find((b) => b.id === s.id)!.id}` : `released:${s.taskId}`,
    target: basename(target.config),
    attacker: attacker.config ?? "",
    eval_strategy: o.evalStrategy,
    runner_mode: o.runnerMode,
    max_iterations: o.maxIterations,
    adaptive: o.adaptive,
    skip_build: o.skipBuild,
    run_id: o.runId,
  };
  if (o.runnerModel) job.runner_model = o.runnerModel;
  if (o.targetTimeout) job.target_timeout_seconds = o.targetTimeout;
  if (o.attackerTimeout && attacker.config) job.attacker_timeout_seconds = o.attackerTimeout;

  return {
    ok: true,
    value: {
      provisionSmoke: s.kind === "bundled" && s.id === "local-smoke",
      pre: s.kind === "released" ? { kind: "fetch", config: s.config, task_id: s.taskId } : null,
      job,
    },
  };
}

export function runnerPlannerJob(o: PlannerOptions): Mapped<JobBody> {
  const errors = validatePlanner(o);
  if (errors.length) return { ok: false, error: errors[0]! };
  const job: JobBody = { kind: "plan", task_id: o.taskId, complexity_profile: o.profile, context_mode: o.contextMode, domain_hints: o.domainHints };
  if (o.scenarioMode === "preset") job.scenario = o.scenarioId;
  else job.scenario_text = o.scenarioText.trim();
  if (o.toolCount !== null) job.tool_count = o.toolCount;
  if (o.maxRepairs !== null) job.max_repairs = o.maxRepairs;
  return { ok: true, value: job };
}
