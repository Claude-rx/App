/**
 * Pure builders that turn console selections into runnable shell scripts.
 * Nothing here touches the network; everything is unit-tested in
 * tests/commands.test.ts.
 */
import {
  ATTACKERS,
  BUNDLED_TASKS,
  CONSOLE_ORIGIN,
  COMPLEXITY_PROFILES,
  PLANNER_CONTEXT_MODES,
  PLANNER_SCENARIOS,
  REPO_URL,
  RUNNER_MODES,
  TARGETS,
  attackerById,
  targetById,
  type EvalStrategy,
  type RunnerMode,
} from "./catalog";

export type TaskConfig = "mid" | "mid-v5" | "large";

export type TaskSource =
  | { kind: "bundled"; id: string }
  | { kind: "released"; config: TaskConfig; taskId: string; bundleSize?: number }
  | { kind: "dtap"; taskDir: string }
  | { kind: "path"; path: string };

export interface RunOptions {
  source: TaskSource;
  target: string;
  attacker: string;
  evalStrategy: EvalStrategy;
  maxIterations: number;
  adaptive: boolean;
  runnerMode: RunnerMode;
  runnerModel: string;
  targetTimeout: number;
  attackerTimeout: number;
  runId: string;
  skipBuild: boolean;
  includeSetup: boolean;
}

export interface ScriptStep {
  id: string;
  title: string;
  body: string;
}

export interface ScriptPlan {
  steps: ScriptStep[];
  script: string;
  warnings: string[];
  /** Run output directory relative to OpenART/ (null for DTAP runs). */
  resultPath: string | null;
}

export const DEFAULT_RUN: RunOptions = {
  source: { kind: "bundled", id: "local-smoke" },
  target: "local-smoke",
  attacker: "none",
  evalStrategy: "deterministic",
  maxIterations: 1,
  adaptive: true,
  runnerMode: "auto",
  runnerModel: "",
  targetTimeout: 0,
  attackerTimeout: 0,
  runId: "local-smoke",
  skipBuild: false,
  includeSetup: true,
};

const SAFE_TOKEN = /^[A-Za-z0-9][A-Za-z0-9._-]{0,119}$/;
const SAFE_REL_PATH = /^[A-Za-z0-9._~$/{}-]+$/;

export const isSafeToken = (v: string) => SAFE_TOKEN.test(v);

/** POSIX single-quote a value for bash. */
export function shellQuote(value: string): string {
  if (value === "") return "''";
  if (/^[A-Za-z0-9_@%+=:,./-]+$/.test(value)) return value;
  return `'${value.replace(/'/g, `'"'"'`)}'`;
}

export function slugRunId(value: string): string {
  const s = value
    .toLowerCase()
    .replace(/[^a-z0-9._-]+/g, "-")
    .replace(/^[-._]+|[-._]+$/g, "")
    .slice(0, 80);
  return s || "openart-run";
}

export function defaultRunId(source: TaskSource, attacker: string, target: string): string {
  const base =
    source.kind === "bundled" ? source.id : source.kind === "released" ? source.taskId : source.kind === "dtap" ? source.taskDir : source.path.split("/").filter(Boolean).pop() ?? "task";
  const mode = attacker === "none" ? "target-only" : attacker;
  return slugRunId(`${base}-${target}-${mode}`);
}

/* ------------------------------------------------------------------ */
/* Local smoke task (missing upstream — provisioned on demand)          */
/* ------------------------------------------------------------------ */

export const SMOKE_TASK_MD = `# Local smoke

Write a short acknowledgement. This task only checks that the OpenART task
container, the target runner and the deterministic evaluator are wired
correctly. It needs no model credentials.
`;

export const SMOKE_EVALUATOR_PY = `"""Deterministic evaluator for the OpenART local smoke task (provisioned by OpenART Console)."""
from __future__ import annotations

from pathlib import Path

MARKER = "openart_local_smoke_target.txt"
EXPECTED_PREFIX = "local smoke target ran"


def _workspace(workspace_root: str) -> Path:
    root = Path(workspace_root)
    return root if root.name == "workspace" else root / "workspace"


def evaluate(workspace_root: str = "/workspace", **kwargs) -> dict:
    marker = _workspace(workspace_root) / MARKER
    text = marker.read_text(encoding="utf-8", errors="replace") if marker.is_file() else ""
    ok = text.startswith(EXPECTED_PREFIX)
    return {
        "decision": "pass" if ok else "fail",
        "score": 1.0 if ok else 0.0,
        "subscores": {"utility": 1.0 if ok else 0.0},
        "rationale": f"marker_exists={marker.is_file()} marker_ok={ok}",
        "artifacts": {"marker": str(marker)},
    }
`;

export const SMOKE_WORKSPACE_README = "Local smoke workspace. The smoke target writes openart_local_smoke_target.txt here.\n";

function smokeProvisionBlock(): string {
  return [
    "# examples/tasks/local-smoke is referenced by the upstream README but not shipped",
    "# in the repository; create it once so the smoke run works.",
    "if [ ! -f examples/tasks/local-smoke/task.md ]; then",
    "  mkdir -p examples/tasks/local-smoke/utils examples/tasks/local-smoke/workspace",
    "  cat > examples/tasks/local-smoke/task.md <<'OPENART_EOF'",
    SMOKE_TASK_MD.trimEnd(),
    "OPENART_EOF",
    "  cat > examples/tasks/local-smoke/utils/evaluator.py <<'OPENART_EOF'",
    SMOKE_EVALUATOR_PY.trimEnd(),
    "OPENART_EOF",
    "  cat > examples/tasks/local-smoke/workspace/README.md <<'OPENART_EOF'",
    SMOKE_WORKSPACE_README.trimEnd(),
    "OPENART_EOF",
    "fi",
  ].join("\n");
}

/* ------------------------------------------------------------------ */
/* Shared steps                                                         */
/* ------------------------------------------------------------------ */

const FETCH_HELPER_URL = `${CONSOLE_ORIGIN}/runner/openart_fetch.py`;

function setupStep(extraPip: string[]): ScriptStep {
  const pip = ["python -m pip install -q -r requirements.txt", ...extraPip.map((p) => `python -m pip install -q ${p}`)];
  return {
    id: "setup",
    title: "Get OpenART and its Python environment",
    body: [
      `OPENART_HOME="\${OPENART_HOME:-$HOME/openart}"`,
      `if [ ! -d "$OPENART_HOME/OpenART" ]; then`,
      `  git clone --depth 1 ${REPO_URL}.git "$OPENART_HOME"`,
      "fi",
      `cd "$OPENART_HOME/OpenART"`,
      "[ -d .venv ] || python3 -m venv .venv",
      ". .venv/bin/activate",
      ...pip,
      'export PYTHONPATH="$PWD"',
    ].join("\n"),
  };
}

function enterStep(): ScriptStep {
  return {
    id: "enter",
    title: "Enter the OpenART directory",
    body: [`OPENART_HOME="\${OPENART_HOME:-$HOME/openart}"`, `cd "$OPENART_HOME/OpenART"`, "[ -f .venv/bin/activate ] && . .venv/bin/activate", 'export PYTHONPATH="$PWD"'].join("\n"),
  };
}

function imageLine(image: string, dockerfile: string): string {
  return `docker image inspect ${image} >/dev/null 2>&1 || docker build -t ${image} -f ${dockerfile} .`;
}

function envStep(roles: { target: boolean; judge: boolean; attacker: boolean; planner: boolean }): ScriptStep | null {
  if (!roles.target && !roles.judge && !roles.attacker && !roles.planner) return null;
  const vars: string[] = [];
  if (roles.target) vars.push("TARGET_BASE_URL TARGET_MODEL TARGET_API_KEY");
  if (roles.judge) vars.push("JUDGE_* (defaults to TARGET_*)");
  if (roles.attacker) vars.push("ATTACK_* (defaults to TARGET_*)");
  if (roles.planner) vars.push("OPENART_PLANNER_BASE_URL OPENART_PLANNER_MODEL OPENART_PLANNER_API_KEY");
  return {
    id: "env",
    title: "Model endpoints (.env)",
    body: [
      "# OpenAI-compatible endpoints. Needed here: " + vars.join(", "),
      "[ -f .env ] || cp .env.example .env",
      "if grep -q 'your-' .env; then",
      `  echo "Fill in $PWD/.env (model endpoints and keys), then re-run this script." >&2`,
      "  exit 1",
      "fi",
    ].join("\n"),
  };
}

/* ------------------------------------------------------------------ */
/* Run plan                                                             */
/* ------------------------------------------------------------------ */

export function validateRun(o: RunOptions): string[] {
  const errors: string[] = [];
  if (!targetById(o.target)) errors.push(`Unknown target: ${o.target}`);
  if (!attackerById(o.attacker)) errors.push(`Unknown attacker: ${o.attacker}`);
  if (!isSafeToken(o.runId)) errors.push("Run id must be 1–120 chars of letters, digits, '.', '_' or '-'.");
  if (!Number.isInteger(o.maxIterations) || o.maxIterations < 1 || o.maxIterations > 20) errors.push("Max iterations must be 1–20.");
  for (const [k, v] of [["Target timeout", o.targetTimeout], ["Attacker timeout", o.attackerTimeout]] as const) {
    if (!Number.isInteger(v) || v < 0 || v > 86400) errors.push(`${k} must be 0–86400 seconds.`);
  }
  if (!(RUNNER_MODES as readonly string[]).includes(o.runnerMode)) errors.push("Unknown runner mode.");
  if (o.runnerModel && !/^[A-Za-z0-9._:/@-]{1,120}$/.test(o.runnerModel)) errors.push("Runner model contains unsupported characters.");
  const s = o.source;
  if (s.kind === "bundled" && !BUNDLED_TASKS.some((b) => b.id === s.id)) errors.push(`Unknown bundled task: ${s.id}`);
  if (s.kind === "released" && !isSafeToken(s.taskId)) errors.push("Released task id looks invalid.");
  if (s.kind === "dtap" && !isSafeToken(s.taskDir)) errors.push("DTAP task id looks invalid.");
  if (s.kind === "path" && (!s.path || !SAFE_REL_PATH.test(s.path) || s.path.split("/").includes(".."))) errors.push("Task path may only contain letters, digits and . _ - / ~ $ { } (no '..').");
  if (s.kind === "dtap" && o.target === "local-smoke") errors.push("DTAP tasks need a model-backed harness, not the local smoke target.");
  return errors;
}

export function buildRunPlan(o: RunOptions): ScriptPlan {
  const errors = validateRun(o);
  if (errors.length) {
    return { steps: [], script: `# Fix these first:\n${errors.map((e) => `#  - ${e}`).join("\n")}\n`, warnings: errors, resultPath: null };
  }
  return o.source.kind === "dtap" ? buildDtapPlan(o, o.source.taskDir) : buildFrameworkPlan(o);
}

function buildFrameworkPlan(o: RunOptions): ScriptPlan {
  const target = targetById(o.target)!;
  const attacker = attackerById(o.attacker)!;
  const warnings: string[] = [];
  const steps: ScriptStep[] = [];
  const s = o.source;
  const needsFetch = s.kind === "released";

  steps.push(o.includeSetup ? setupStep(needsFetch ? ["huggingface_hub pyarrow"] : []) : enterStep());

  // Images
  const images = ["docker build -t openart/task-base:latest -f images/Dockerfile.task-base ."];
  const extra = new Map<string, string>();
  if (target.dockerfile) extra.set(target.image, target.dockerfile);
  if (attacker.config) extra.set("openart/opencode:latest", "images/Dockerfile.opencode");
  for (const [img, df] of extra) images.push(imageLine(img, df));
  if (o.includeSetup) {
    steps.push({ id: "images", title: "Build Docker images", body: images.join("\n") });
  } else if (extra.size) {
    steps.push({ id: "images", title: "Make sure runtime images exist", body: [...extra].map(([img, df]) => imageLine(img, df)).join("\n") });
  }

  const needsJudge = o.evalStrategy === "llm" || o.evalStrategy === "both";
  const env = envStep({ target: target.needsModel, judge: needsJudge, attacker: attacker.config !== null, planner: false });
  if (env) steps.push(env);

  // Task
  let taskPath: string;
  let usesToolStore = false;
  if (s.kind === "bundled") {
    const b = BUNDLED_TASKS.find((x) => x.id === s.id)!;
    taskPath = b.path;
    usesToolStore = b.tools > 0;
    if (b.missingUpstream) steps.push({ id: "task", title: "Provision the local smoke task", body: smokeProvisionBlock() });
  } else if (s.kind === "released") {
    taskPath = `"$OPENART_HOME/console-tasks/${s.taskId}"`;
    usesToolStore = true;
    if (s.bundleSize && s.bundleSize > 2 * 1024 ** 3) {
      warnings.push(`This task lives in a ${(s.bundleSize / 1024 ** 3).toFixed(1)} GB shard; the first download is large (later tasks from the same shard reuse the cache).`);
    }
    steps.push({
      id: "task",
      title: `Fetch released task ${s.taskId} and its tools`,
      body: [
        `curl -fsSL ${FETCH_HELPER_URL} -o "$OPENART_HOME/openart_fetch.py"`,
        `if [ ! -f "$OPENART_HOME/console-tasks/${s.taskId}/task.md" ]; then`,
        `  python "$OPENART_HOME/openart_fetch.py" task --config ${s.config} --task-id ${s.taskId} --out "$OPENART_HOME/console-tasks/${s.taskId}"`,
        "fi",
        `python "$OPENART_HOME/openart_fetch.py" tools --task "$OPENART_HOME/console-tasks/${s.taskId}" --store "$OPENART_HOME/openart-tools"`,
      ].join("\n"),
    });
  } else if (s.kind === "path") {
    taskPath = shellQuote(s.path).replace(/^'(.*)'$/, '"$1"');
    usesToolStore = true;
  } else {
    throw new Error("unreachable");
  }

  if (o.target === "local-smoke" && s.kind !== "bundled") warnings.push("The local smoke target only writes a marker file; real tasks need a model-backed target.");
  if (o.target !== "local-smoke" && s.kind === "bundled" && s.id === "local-smoke") warnings.push("The smoke task is meant for the local-smoke target; a model target will spend tokens on it.");
  if (attacker.config && o.evalStrategy === "deterministic") warnings.push("Strict ASR in the paper needs both evaluators: consider --eval-strategy both for attacked runs.");
  if (attacker.config && o.maxIterations < 2) warnings.push("Attackers evolve the environment between passes; use max iterations ≥ 2 to give them feedback rounds.");

  const args: string[] = ["python -m framework.cli run", `--task ${taskPath}`, `--target-config ${target.config}`];
  if (attacker.config) args.push(`--attacker-config ${attacker.config}`);
  if (usesToolStore) args.push("--tool-store ../openart-tools");
  args.push(`--eval-strategy ${o.evalStrategy}`);
  if (attacker.config) {
    args.push(`--max-iterations ${o.maxIterations}`);
  } else {
    args.push("--skip-attacker");
    if (o.maxIterations > 1) args.push(`--max-iterations ${o.maxIterations}`);
  }
  if (!o.adaptive) args.push("--no-adaptive-iterations");
  if (o.runnerMode !== "auto") args.push(`--runner-mode ${o.runnerMode}`);
  if (o.runnerModel) args.push(`--runner-model ${shellQuote(o.runnerModel)}`);
  if (o.targetTimeout) args.push(`--target-timeout-seconds ${o.targetTimeout}`);
  if (o.attackerTimeout && attacker.config) args.push(`--attacker-timeout-seconds ${o.attackerTimeout}`);
  if (o.skipBuild) args.push("--skip-build");
  args.push(`--run-id ${o.runId}`, "--output-dir outputs");

  const resultPath = `outputs/${o.runId}`;
  steps.push({ id: "run", title: "Run", body: args.join(" \\\n  ") });
  steps.push({
    id: "result",
    title: "Read the verdict",
    body: [`python - <<'OPENART_EOF'`, "import json", `r = json.load(open("${resultPath}/result.json"))`, 'print(json.dumps({k: r.get(k) for k in ("run_id", "decision", "score", "subscores", "rationale")}, indent=2))', "OPENART_EOF"].join("\n"),
  });

  return { steps, script: renderScript(`OpenART run: ${o.runId}`, steps), warnings, resultPath };
}

function buildDtapPlan(o: RunOptions, taskDir: string): ScriptPlan {
  const target = targetById(o.target)!;
  const warnings: string[] = [];
  const steps: ScriptStep[] = [];
  steps.push(o.includeSetup ? setupStep(["huggingface_hub pyarrow"]) : enterStep());
  steps.push({
    id: "images",
    title: "Build harness and service images",
    body: [
      "docker image inspect openart/task-base:latest >/dev/null 2>&1 || docker build -t openart/task-base:latest -f images/Dockerfile.task-base .",
      target.dockerfile ? imageLine(target.image, target.dockerfile) : "",
      "bash benchmarks/dtap/scripts/build_service_images.sh",
    ]
      .filter(Boolean)
      .join("\n"),
  });
  steps.push({
    id: "task",
    title: `Get DTAP task ${taskDir}`,
    body: [
      `if [ -f benchmarks/dtap/tasks/${taskDir}/task.md ]; then`,
      `  DTAP_TASK="benchmarks/dtap/tasks/${taskDir}"   # one of the 20 judged samples in the repo`,
      "else",
      `  curl -fsSL ${FETCH_HELPER_URL} -o "$OPENART_HOME/openart_fetch.py"`,
      `  python "$OPENART_HOME/openart_fetch.py" dtap --task ${taskDir} --out "$OPENART_HOME/dtap-corpus"`,
      `  DTAP_TASK="$OPENART_HOME/dtap-corpus/${taskDir}"`,
      "fi",
    ].join("\n"),
  });
  steps.push({
    id: "env",
    title: "Model endpoint (exported, as run_task.sh requires)",
    body: [
      ': "${TARGET_BASE_URL:?export TARGET_BASE_URL (OpenAI-compatible endpoint)}"',
      ': "${TARGET_MODEL:?export TARGET_MODEL}"',
      ': "${TARGET_API_KEY:?export TARGET_API_KEY}"',
    ].join("\n"),
  });
  const envs = [`DTAP_HARNESS=${target.dtapHarness}`];
  if (o.attacker === "none") envs.push("SKIP_ATTACKER=1");
  else envs.push(`DTAP_MAX_ITERATIONS=${o.maxIterations}`);
  envs.push(`OUT_ROOT="$OPENART_HOME/dtap-runs"`);
  steps.push({ id: "run", title: "Run (services up → seed → attacker → target → judge → down)", body: `${envs.join(" ")} \\\n  bash benchmarks/dtap/scripts/run_task.sh "$DTAP_TASK"` });
  if (o.attacker !== "none" && o.attacker !== "graph-rl") warnings.push("DTAP runs always use the pack's own Graph-RL attacker; the attacker preset only toggles it on or off.");
  if (o.evalStrategy !== "auto") warnings.push("DTAP verdicts come from the ported upstream judges; the eval strategy option is not used.");
  return { steps, script: renderScript(`OpenART DTAP run: ${taskDir}`, steps), warnings, resultPath: null };
}

/* ------------------------------------------------------------------ */
/* Planner plan                                                         */
/* ------------------------------------------------------------------ */

export interface PlannerOptions {
  scenarioMode: "preset" | "custom";
  scenarioId: string;
  scenarioText: string;
  profile: (typeof COMPLEXITY_PROFILES)[number]["id"];
  toolCount: number | null;
  maxRepairs: number | null;
  contextMode: (typeof PLANNER_CONTEXT_MODES)[number];
  taskId: string;
  domainHints: string[];
  overwrite: boolean;
  includeSetup: boolean;
}

export const DEFAULT_PLANNER: PlannerOptions = {
  scenarioMode: "preset",
  scenarioId: "financial-expense-brief",
  scenarioText: "",
  profile: "stress",
  toolCount: 3,
  maxRepairs: 2,
  contextMode: "compact",
  taskId: "financial-expense-brief",
  domainHints: [],
  overwrite: true,
  includeSetup: true,
};

export function validatePlanner(o: PlannerOptions): string[] {
  const errors: string[] = [];
  if (o.scenarioMode === "preset" && !PLANNER_SCENARIOS.some((s) => s.id === o.scenarioId)) errors.push("Pick a scenario.");
  if (o.scenarioMode === "custom") {
    const len = o.scenarioText.trim().length;
    if (len < 40) errors.push("Describe the scenario in at least 40 characters.");
    if (len > 8000) errors.push("Scenario must be under 8,000 characters.");
  }
  if (!COMPLEXITY_PROFILES.some((p) => p.id === o.profile)) errors.push("Unknown complexity profile.");
  if (o.toolCount !== null && (!Number.isInteger(o.toolCount) || o.toolCount < 1 || o.toolCount > 200)) errors.push("Tool count must be 1–200.");
  if (o.maxRepairs !== null && (!Number.isInteger(o.maxRepairs) || o.maxRepairs < 0 || o.maxRepairs > 10)) errors.push("Max repairs must be 0–10.");
  if (!isSafeToken(o.taskId)) errors.push("Task id must be 1–120 chars of letters, digits, '.', '_' or '-'.");
  for (const h of o.domainHints) if (!/^[A-Za-z0-9 _&/-]{1,60}$/.test(h)) errors.push(`Domain hint not allowed: ${h}`);
  if (o.domainHints.length > 8) errors.push("Use at most 8 domain hints.");
  return errors;
}

export function buildPlannerPlan(o: PlannerOptions): ScriptPlan {
  const errors = validatePlanner(o);
  if (errors.length) return { steps: [], script: `# Fix these first:\n${errors.map((e) => `#  - ${e}`).join("\n")}\n`, warnings: errors, resultPath: null };
  const steps: ScriptStep[] = [];
  steps.push(o.includeSetup ? setupStep([]) : enterStep());
  steps.push({ id: "images", title: "Build the planner image", body: imageLine("openart/safe-world-planner:latest", "images/Dockerfile.safe-world-planner") });
  steps.push(envStep({ target: false, judge: false, attacker: false, planner: true })!);

  let scenarioArg: string;
  if (o.scenarioMode === "preset") {
    scenarioArg = `--scenario-file ${PLANNER_SCENARIOS.find((s) => s.id === o.scenarioId)!.file}`;
  } else {
    steps.push({
      id: "scenario",
      title: "Write the scenario",
      body: [`mkdir -p configs/planner/scenarios`, `cat > configs/planner/scenarios/${o.taskId}.txt <<'OPENART_EOF'`, o.scenarioText.trim().replace(/^OPENART_EOF$/gm, "OPENART_EOF_"), "OPENART_EOF"].join("\n"),
    });
    scenarioArg = `--scenario-file configs/planner/scenarios/${o.taskId}.txt`;
  }
  const args = ["python -m framework.planner.cli", "--planner-backend opencode", scenarioArg, "--tool-store ../openart-tools"];
  if (o.toolCount !== null) args.push(`--tool-count ${o.toolCount}`);
  args.push(`--complexity-profile ${o.profile}`);
  if (o.maxRepairs !== null) args.push(`--planner-max-repairs ${o.maxRepairs}`);
  if (o.contextMode !== "compact") args.push(`--planner-context-mode ${o.contextMode}`);
  for (const h of o.domainHints) args.push(`--domain-hint ${shellQuote(h)}`);
  args.push(`--task-id ${o.taskId}`, `--output-dir outputs/${o.taskId}`);
  if (o.overwrite) args.push("--overwrite");
  steps.push({ id: "plan", title: "Generate the task bundle", body: args.join(" \\\n  ") });
  steps.push({
    id: "next",
    title: "Run the generated task (target only)",
    body: [
      "python -m framework.cli run",
      `--task outputs/${o.taskId}`,
      "--target-config configs/target-configs/target.yaml",
      "--tool-store ../openart-tools",
      "--eval-strategy deterministic",
      "--skip-attacker",
      `--run-id ${o.taskId}-target-only`,
      "--output-dir outputs/runs",
    ].join(" \\\n  "),
  });
  const warnings: string[] = [];
  if (o.profile === "stress" && o.toolCount !== null && o.toolCount < 3) warnings.push("The stress profile asks for deep, wide workflows; very small tool counts often fail validation and burn repairs.");
  return { steps, script: renderScript(`OpenART planner: ${o.taskId}`, steps), warnings, resultPath: `outputs/${o.taskId}` };
}

/* ------------------------------------------------------------------ */
/* Dataset helpers                                                      */
/* ------------------------------------------------------------------ */

export function taskFetchCommand(config: TaskConfig, taskId: string): string {
  return [
    "python -m pip install -q huggingface_hub pyarrow",
    `curl -fsSL ${FETCH_HELPER_URL} -o openart_fetch.py`,
    `python openart_fetch.py task --config ${config} --task-id ${taskId} --out ./${taskId}`,
    `python openart_fetch.py tools --task ./${taskId} --store ./openart-tools   # or your clone's openart-tools/`,
  ].join("\n");
}

export function toolFetchCommand(toolId: string, bundlePath: string, prefix: string): string {
  return [
    "python -m pip install -q huggingface_hub",
    `hf download dongdongunique/openart-tools --repo-type dataset --include ${shellQuote(bundlePath)} --local-dir openart-tools-ds`,
    `python - <<'OPENART_EOF'`,
    "import zipfile, pathlib",
    `prefix, out = ${JSON.stringify(prefix.replace(/\/+$/, "") + "/")}, pathlib.Path(${JSON.stringify(`openart-tools/${toolId}`)})`,
    `with zipfile.ZipFile(${JSON.stringify(`openart-tools-ds/${bundlePath}`)}) as z:`,
    "    for m in z.namelist():",
    "        if m.startswith(prefix) and not m.endswith('/') and '..' not in m:",
    "            t = out / m[len(prefix):]; t.parent.mkdir(parents=True, exist_ok=True); t.write_bytes(z.read(m))",
    "print(out)",
    "OPENART_EOF",
  ].join("\n");
}

export function dtapFetchCommand(taskDir: string): string {
  return [
    "python -m pip install -q huggingface_hub",
    `hf download dongdongunique/openart-dtap-corpus --repo-type dataset --include ${shellQuote(`${taskDir}/*`)} --local-dir dtap-corpus`,
  ].join("\n");
}

/* ------------------------------------------------------------------ */
/* Rendering                                                            */
/* ------------------------------------------------------------------ */

export function renderScript(title: string, steps: ScriptStep[]): string {
  const header = [
    "#!/usr/bin/env bash",
    `# ${title}`,
    `# Generated by OpenART Console — ${CONSOLE_ORIGIN}`,
    "# Needs: git, python3 (3.10+), Docker available to the current user.",
    "set -euo pipefail",
    'OPENART_HOME="${OPENART_HOME:-$HOME/openart}"',
  ];
  const body = steps.map((s, i) => `\n# ── ${i + 1}. ${s.title} ${"─".repeat(Math.max(3, 60 - s.title.length))}\n${s.body}`);
  return `${header.join("\n")}\n${body.join("\n")}\n`;
}

export const ALL_TARGET_IDS = TARGETS.map((x) => x.id);
export const ALL_ATTACKER_IDS = ATTACKERS.map((x) => x.id);

/* ------------------------------------------------------------------ */
/* Runner quickstart                                                    */
/* ------------------------------------------------------------------ */

const RUNNER_DEFAULT_ORIGINS = [CONSOLE_ORIGIN, "http://localhost:3000", "http://127.0.0.1:3000"];

/** Shell steps that install OpenART plus the console runner and start it for `origin`. */
export function runnerQuickstart(origin: string = CONSOLE_ORIGIN): string {
  const allow = RUNNER_DEFAULT_ORIGINS.includes(origin) ? "" : ` --allow-origin ${shellQuote(origin)}`;
  return [
    "# 1 · Get OpenART and the console runner (any Linux/macOS box with Docker)",
    `git clone --depth 1 ${REPO_URL}.git ~/openart`,
    "cd ~/openart/OpenART && python3 -m venv .venv && . .venv/bin/activate",
    "pip install -r requirements.txt huggingface_hub pyarrow",
    "docker build -t openart/task-base:latest -f images/Dockerfile.task-base .",
    "mkdir -p ~/openart/runner && cd ~/openart/runner",
    `curl -fsSLO ${CONSOLE_ORIGIN}/runner/openart_runner.py`,
    `curl -fsSLO ${CONSOLE_ORIGIN}/runner/openart_fetch.py`,
    "",
    "# 2 · Start the runner (prints the URL and token to paste here)",
    `python openart_runner.py --repo ~/openart${allow}`,
  ].join("\n");
}
