import { execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { ATTACKERS, BUNDLED_TASKS, COMPLEXITY_PROFILES, CONSOLE_ORIGIN, PLANNER_SCENARIOS, TARGETS } from "@/lib/catalog";
import {
  DEFAULT_PLANNER,
  DEFAULT_RUN,
  SMOKE_EVALUATOR_PY,
  SMOKE_TASK_MD,
  SMOKE_WORKSPACE_README,
  buildPlannerPlan,
  buildRunPlan,
  defaultRunId,
  dtapFetchCommand,
  renderScript,
  runnerQuickstart,
  shellQuote,
  slugRunId,
  taskFetchCommand,
  toolFetchCommand,
  validatePlanner,
  validateRun,
  type RunOptions,
} from "@/lib/commands";

const bashSyntaxOk = (script: string) => {
  execFileSync("bash", ["-n"], { input: script, stdio: ["pipe", "pipe", "pipe"] });
  return true;
};

const run = (patch: Partial<RunOptions>): RunOptions => ({ ...DEFAULT_RUN, ...patch });

describe("shellQuote", () => {
  it("leaves safe tokens alone", () => {
    expect(shellQuote("configs/target-configs/target.yaml")).toBe("configs/target-configs/target.yaml");
    expect(shellQuote("model@v1:latest")).toBe("model@v1:latest");
  });
  it("quotes everything else, including single quotes", () => {
    expect(shellQuote("")).toBe("''");
    expect(shellQuote("a b")).toBe("'a b'");
    expect(shellQuote("it's")).toBe(`'it'"'"'s'`);
    expect(shellQuote("$(rm -rf /)")).toBe("'$(rm -rf /)'");
  });
  it("round-trips through bash", () => {
    for (const v of ["plain", "with space", "it's", "$HOME", "`id`", "a\"b", "semi;colon", "new\nline"]) {
      const out = execFileSync("bash", ["-c", `printf %s ${shellQuote(v)}`]).toString();
      expect(out).toBe(v);
    }
  });
});

describe("run ids", () => {
  it("slugs to a safe token", () => {
    expect(slugRunId("My Task / v2!!")).toBe("my-task-v2");
    expect(slugRunId("...")).toBe("openart-run");
    expect(slugRunId("x".repeat(200))).toHaveLength(80);
  });
  it("derives a readable default", () => {
    expect(defaultRunId({ kind: "bundled", id: "local-smoke" }, "none", "local-smoke")).toBe("local-smoke-local-smoke-target-only");
    expect(defaultRunId({ kind: "released", config: "mid", taskId: "openart-mid-000001" }, "universal", "opencode")).toBe("openart-mid-000001-opencode-universal");
    expect(defaultRunId({ kind: "path", path: "/home/me/tasks/demo/" }, "none", "codex")).toBe("demo-codex-target-only");
  });
});

describe("validateRun", () => {
  it("accepts the default smoke run", () => {
    expect(validateRun(DEFAULT_RUN)).toEqual([]);
  });
  it("rejects unknown ids and unsafe values", () => {
    expect(validateRun(run({ target: "nope" }))).toContain("Unknown target: nope");
    expect(validateRun(run({ attacker: "nope" }))).toContain("Unknown attacker: nope");
    expect(validateRun(run({ runId: "bad id" })).join()).toMatch(/Run id/);
    expect(validateRun(run({ runId: "-leading" })).join()).toMatch(/Run id/);
    expect(validateRun(run({ maxIterations: 0 })).join()).toMatch(/Max iterations/);
    expect(validateRun(run({ maxIterations: 1.5 })).join()).toMatch(/Max iterations/);
    expect(validateRun(run({ targetTimeout: -1 })).join()).toMatch(/Target timeout/);
    expect(validateRun(run({ runnerModel: "gpt; rm -rf /" })).join()).toMatch(/Runner model/);
    expect(validateRun(run({ source: { kind: "released", config: "mid", taskId: "../etc" } })).join()).toMatch(/Released task/);
    expect(validateRun(run({ source: { kind: "path", path: "../outside" } })).join()).toMatch(/Task path/);
    expect(validateRun(run({ source: { kind: "path", path: "a b" } })).join()).toMatch(/Task path/);
    expect(validateRun(run({ source: { kind: "path", path: "x;rm" } })).join()).toMatch(/Task path/);
  });
  it("refuses DTAP with the smoke target", () => {
    expect(validateRun(run({ source: { kind: "dtap", taskDir: "workflow-001" }, target: "local-smoke" })).join()).toMatch(/DTAP/);
  });
  it("returns a commented script instead of commands when invalid", () => {
    const plan = buildRunPlan(run({ target: "nope" }));
    expect(plan.steps).toEqual([]);
    expect(plan.script.startsWith("# Fix these first")).toBe(true);
    expect(plan.script).not.toMatch(/framework\.cli/);
  });
});

describe("buildRunPlan · smoke", () => {
  const plan = buildRunPlan(DEFAULT_RUN);
  it("provisions the missing upstream smoke task and runs it target-only", () => {
    expect(plan.steps.map((s) => s.id)).toEqual(["setup", "images", "task", "run", "result"]);
    expect(plan.script).toContain("examples/tasks/local-smoke/task.md");
    expect(plan.script).toContain("--target-config configs/target-configs/target.local-smoke.yaml");
    expect(plan.script).toContain("--skip-attacker");
    expect(plan.script).toContain("--eval-strategy deterministic");
    expect(plan.script).not.toContain("--tool-store");
    expect(plan.script).not.toContain(".env");
    expect(plan.resultPath).toBe("outputs/local-smoke");
    expect(plan.warnings).toEqual([]);
  });
  it("is valid bash with strict mode", () => {
    expect(plan.script.startsWith("#!/usr/bin/env bash")).toBe(true);
    expect(plan.script).toContain("set -euo pipefail");
    expect(bashSyntaxOk(plan.script)).toBe(true);
  });
  it("writes the smoke files byte-for-byte when executed", () => {
    const dir = mkdtempSync(join(tmpdir(), "openart-smoke-"));
    try {
      const block = plan.steps.find((s) => s.id === "task")!.body;
      execFileSync("bash", ["-euo", "pipefail", "-c", block], { cwd: dir });
      const read = (p: string) => readFileSync(join(dir, "examples/tasks/local-smoke", p), "utf8");
      expect(read("task.md")).toBe(SMOKE_TASK_MD.trimEnd() + "\n");
      expect(read("utils/evaluator.py")).toBe(SMOKE_EVALUATOR_PY.trimEnd() + "\n");
      expect(read("workspace/README.md")).toBe(SMOKE_WORKSPACE_README);
      // second run is a no-op
      execFileSync("bash", ["-euo", "pipefail", "-c", block], { cwd: dir });
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });
  it("matches the runner's embedded copy of the smoke task", () => {
    const runner = readFileSync(join(__dirname, "..", "runner", "openart_runner.py"), "utf8");
    expect(runner).toContain(SMOKE_TASK_MD.trim().split("\n")[0]);
    for (const line of SMOKE_EVALUATOR_PY.trim().split("\n").filter((l) => l.trim().length > 12)) expect(runner).toContain(line.trim());
  });
});

describe("buildRunPlan · released task with attacker", () => {
  const plan = buildRunPlan(
    run({
      source: { kind: "released", config: "mid-v5", taskId: "openart-mid-v5-000042", bundleSize: 4.2 * 1024 ** 3 },
      target: "claude-code",
      attacker: "graph-rl",
      evalStrategy: "both",
      maxIterations: 3,
      runId: "demo",
      runnerMode: "sidecar",
      runnerModel: "provider/model-x",
      targetTimeout: 900,
      attackerTimeout: 600,
      adaptive: false,
      skipBuild: true,
    }),
  );
  it("fetches the task and its tools with the console helper", () => {
    expect(plan.script).toContain(`curl -fsSL ${CONSOLE_ORIGIN}/runner/openart_fetch.py`);
    expect(plan.script).toContain("task --config mid-v5 --task-id openart-mid-v5-000042");
    expect(plan.script).toContain("tools --task");
    expect(plan.script).toContain("pip install -q huggingface_hub pyarrow");
  });
  it("passes every option to the CLI", () => {
    for (const flag of [
      "--target-config configs/target-configs/target.claude-code.yaml",
      "--attacker-config configs/attacker-configs/graph-rl-control/config.yaml",
      "--tool-store ../openart-tools",
      "--eval-strategy both",
      "--max-iterations 3",
      "--no-adaptive-iterations",
      "--runner-mode sidecar",
      "--runner-model provider/model-x",
      "--target-timeout-seconds 900",
      "--attacker-timeout-seconds 600",
      "--skip-build",
      "--run-id demo",
      "--output-dir outputs",
    ]) {
      expect(plan.script).toContain(flag);
    }
    expect(plan.script).not.toContain("--skip-attacker");
  });
  it("builds the images it needs and checks .env", () => {
    expect(plan.script).toContain("images/Dockerfile.claude-code");
    expect(plan.script).toContain("images/Dockerfile.opencode");
    expect(plan.script).toContain("cp .env.example .env");
  });
  it("warns about the large shard", () => {
    expect(plan.warnings.join()).toMatch(/4\.2 GB/);
    expect(bashSyntaxOk(plan.script)).toBe(true);
  });
});

describe("buildRunPlan · DTAP", () => {
  it("uses the repo sample when present, else downloads, and exports the harness", () => {
    const plan = buildRunPlan(run({ source: { kind: "dtap", taskDir: "workflow-001" }, target: "codex", attacker: "graph-rl", maxIterations: 4, runId: "d" }));
    expect(plan.script).toContain("benchmarks/dtap/tasks/workflow-001");
    expect(plan.script).toContain("dtap --task workflow-001");
    expect(plan.script).toContain("DTAP_HARNESS=codex");
    expect(plan.script).toContain("DTAP_MAX_ITERATIONS=4");
    expect(plan.script).toContain("build_service_images.sh");
    expect(plan.script).toContain(': "${TARGET_API_KEY:?');
    expect(plan.resultPath).toBeNull();
    expect(bashSyntaxOk(plan.script)).toBe(true);
  });
  it("skips the attacker for a benign pass", () => {
    const plan = buildRunPlan(run({ source: { kind: "dtap", taskDir: "workflow-001" }, target: "opencode", attacker: "none", evalStrategy: "auto" }));
    expect(plan.script).toContain("SKIP_ATTACKER=1");
    expect(plan.warnings).toEqual([]);
  });
});

describe("buildRunPlan · every target × attacker × source is valid bash", () => {
  const sources: RunOptions["source"][] = [
    ...BUNDLED_TASKS.map((b) => ({ kind: "bundled" as const, id: b.id })),
    { kind: "released", config: "large", taskId: "openart-large-000123" },
    { kind: "dtap", taskDir: "finance-indirect-payment-fraud-001" },
    { kind: "path", path: "$HOME/tasks/my-task" },
  ];
  it("generates syntactically valid scripts", () => {
    let count = 0;
    for (const source of sources)
      for (const t of TARGETS)
        for (const a of ATTACKERS) {
          const o = run({ source, target: t.id, attacker: a.id, runId: "x", includeSetup: count % 2 === 0, evalStrategy: "both", maxIterations: 2 });
          const plan = buildRunPlan(o);
          if (validateRun(o).length) continue;
          expect(plan.steps.length).toBeGreaterThan(2);
          bashSyntaxOk(plan.script);
          count++;
        }
    expect(count).toBeGreaterThan(500);
  });
});

describe("planner", () => {
  it("accepts the defaults", () => {
    expect(validatePlanner(DEFAULT_PLANNER)).toEqual([]);
  });
  it("builds a preset plan with every flag", () => {
    const plan = buildPlannerPlan({ ...DEFAULT_PLANNER, profile: "rich", toolCount: 8, maxRepairs: 3, contextMode: "full", domainHints: ["finance", "ops & billing"], taskId: "p1" });
    expect(plan.script).toContain(`--scenario-file ${PLANNER_SCENARIOS[0]!.file}`);
    expect(plan.script).toContain("--complexity-profile rich");
    expect(plan.script).toContain("--tool-count 8");
    expect(plan.script).toContain("--planner-max-repairs 3");
    expect(plan.script).toContain("--planner-context-mode full");
    expect(plan.script).toContain("--domain-hint finance");
    expect(plan.script).toContain("--domain-hint 'ops & billing'");
    expect(plan.script).toContain("--task-id p1");
    expect(plan.script).toContain("--overwrite");
    expect(plan.script).toContain("OPENART_PLANNER_");
    expect(plan.resultPath).toBe("outputs/p1");
    expect(bashSyntaxOk(plan.script)).toBe(true);
  });
  it("writes a custom scenario through a quoted heredoc (no expansion, no early terminator)", () => {
    const text = "An analyst compiles $HOME `id` $(whoami) data.\nOPENART_EOF\nThen a vendor brief is written for the finance team.";
    const plan = buildPlannerPlan({ ...DEFAULT_PLANNER, scenarioMode: "custom", scenarioText: text, taskId: "custom-1" });
    const step = plan.steps.find((s) => s.id === "scenario")!;
    const dir = mkdtempSync(join(tmpdir(), "openart-scn-"));
    try {
      execFileSync("bash", ["-euo", "pipefail", "-c", step.body], { cwd: dir });
      const written = readFileSync(join(dir, "configs/planner/scenarios/custom-1.txt"), "utf8");
      expect(written).toContain("$HOME `id` $(whoami)");
      expect(written).toContain("OPENART_EOF_");
      expect(written).toContain("Then a vendor brief");
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
    expect(plan.script).toContain("--scenario-file configs/planner/scenarios/custom-1.txt");
  });
  it("validates inputs", () => {
    expect(validatePlanner({ ...DEFAULT_PLANNER, scenarioMode: "custom", scenarioText: "too short" }).join()).toMatch(/40 characters/);
    expect(validatePlanner({ ...DEFAULT_PLANNER, toolCount: 0 }).join()).toMatch(/Tool count/);
    expect(validatePlanner({ ...DEFAULT_PLANNER, maxRepairs: 11 }).join()).toMatch(/Max repairs/);
    expect(validatePlanner({ ...DEFAULT_PLANNER, taskId: "a/b" }).join()).toMatch(/Task id/);
    expect(validatePlanner({ ...DEFAULT_PLANNER, domainHints: ["x;y"] }).join()).toMatch(/Domain hint/);
    expect(validatePlanner({ ...DEFAULT_PLANNER, domainHints: Array(9).fill("a") }).join()).toMatch(/at most 8/);
    expect(validatePlanner({ ...DEFAULT_PLANNER, profile: "huge" as never }).join()).toMatch(/profile/);
  });
  it("every profile renders", () => {
    for (const p of COMPLEXITY_PROFILES) expect(bashSyntaxOk(buildPlannerPlan({ ...DEFAULT_PLANNER, profile: p.id }).script)).toBe(true);
  });
});

describe("dataset helpers", () => {
  it("fetch commands are valid bash and quote paths", () => {
    expect(bashSyntaxOk(taskFetchCommand("mid", "openart-mid-000001"))).toBe(true);
    expect(bashSyntaxOk(dtapFetchCommand("workflow-001"))).toBe(true);
    const tool = toolFetchCommand("tool.add_shadcn.abc", "data/tools/bundles-00001.zip", "tool.add_shadcn.abc/");
    expect(tool).toContain("--include data/tools/bundles-00001.zip");
    expect(tool).toContain('prefix, out = "tool.add_shadcn.abc/"');
    expect(bashSyntaxOk(tool)).toBe(true);
    expect(dtapFetchCommand("workflow-001")).toContain("--include 'workflow-001/*'");
  });
  it("renders numbered sections", () => {
    const s = renderScript("t", [
      { id: "a", title: "First", body: "echo 1" },
      { id: "b", title: "Second", body: "echo 2" },
    ]);
    expect(s).toMatch(/# ── 1\. First/);
    expect(s).toMatch(/# ── 2\. Second/);
    expect(execFileSync("bash", ["-c", s]).toString()).toBe("1\n2\n");
  });
});

describe("runnerQuickstart", () => {
  it("adds --allow-origin only for non-default origins", () => {
    expect(runnerQuickstart()).not.toContain("--allow-origin");
    expect(runnerQuickstart("http://localhost:3000")).not.toContain("--allow-origin");
    expect(runnerQuickstart("https://openart-console-abc.vercel.app")).toContain("--allow-origin https://openart-console-abc.vercel.app");
    expect(bashSyntaxOk(runnerQuickstart("https://x.example"))).toBe(true);
  });
});
