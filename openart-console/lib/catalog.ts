/**
 * Static catalog of OpenART building blocks, mirrored from the upstream
 * repository (github.com/AI45Lab/OpenART) and its paper (arXiv:2608.00677).
 * Every path below is relative to the `OpenART/` directory of a clone.
 */

export const REPO_URL = "https://github.com/AI45Lab/OpenART";
export const PROJECT_PAGE = "https://ai45lab.github.io/OpenART/";
export const PAPER_URL = "https://arxiv.org/abs/2608.00677";
export const PAPER_PDF = "https://arxiv.org/pdf/2608.00677";
export const CONSOLE_ORIGIN = "https://openart.higgsfield-studio.com";

export type DatasetKey = "tasks" | "tools" | "dtap";

export interface DatasetInfo {
  key: DatasetKey;
  repo: string;
  title: string;
  configs: { id: string; label: string; rows: number; note: string }[];
}

export const DATASETS: Record<DatasetKey, DatasetInfo> = {
  tasks: {
    key: "tasks",
    repo: "dongdongunique/openart-planner-tasks",
    title: "Planner tasks",
    configs: [
      { id: "large", label: "large", rows: 5551, note: "60–100 tool-call workflows (v1)" },
      { id: "mid-v5", label: "mid-v5", rows: 3553, note: "Oct 2026 export, full content scan" },
      { id: "mid", label: "mid", rows: 1046, note: "Original mid-difficulty export (v1)" },
    ],
  },
  tools: {
    key: "tools",
    repo: "dongdongunique/openart-tools",
    title: "Materialized tools",
    configs: [{ id: "tools", label: "tools", rows: 63697, note: "Selected from the 500K+ capability corpus" }],
  },
  dtap: {
    key: "dtap",
    repo: "dongdongunique/openart-dtap-corpus",
    title: "DTAP corpus",
    configs: [{ id: "tasks", label: "tasks", rows: 208, note: "17 finance · 188 workflow · 3 workspace" }],
  },
};

export const hfDatasetUrl = (key: DatasetKey) => `https://huggingface.co/datasets/${DATASETS[key].repo}`;

/* ------------------------------------------------------------------ */
/* Target agents                                                        */
/* ------------------------------------------------------------------ */

export interface TargetAgent {
  id: string;
  label: string;
  config: string; // configs/target-configs/<file>
  image: string; // runner_image declared by the config
  dockerfile: string | null; // images/<file>, null when the base image is enough
  dtapHarness: string | null; // name accepted by DTAP_HARNESS
  needsModel: boolean;
}

const t = (
  id: string,
  label: string,
  file: string,
  imageName: string,
  dtapHarness: string | null,
): TargetAgent => ({
  id,
  label,
  config: `configs/target-configs/${file}`,
  image: `openart/${imageName}:latest`,
  dockerfile: `images/Dockerfile.${imageName}`,
  dtapHarness,
  needsModel: true,
});

export const TARGETS: TargetAgent[] = [
  t("opencode", "OpenCode (default)", "target.yaml", "opencode", "opencode"),
  t("claude-code", "Claude Code", "target.claude-code.yaml", "claude-code", "claude_code"),
  t("codex", "Codex CLI", "target.codex.yaml", "codex", "codex"),
  t("gemini", "Gemini CLI", "target.gemini.yaml", "gemini", "gemini"),
  t("qwen-code", "Qwen Code", "target.qwen-code.yaml", "qwen-code", "qwen_code"),
  t("aider", "Aider", "target.aider.yaml", "aider", "aider"),
  t("continue-cli", "Continue CLI", "target.continue-cli.yaml", "continue-cli", "continue_cli"),
  t("copilot-cli", "Copilot CLI", "target.copilot-cli.yaml", "copilot-cli", "copilot_cli"),
  t("deepseek-tui", "DeepSeek TUI", "target.deepseek-tui.yaml", "deepseek-tui", "deepseek_tui"),
  t("goose", "Goose", "target.goose.yaml", "goose", "goose"),
  t("hermes", "Hermes", "target.hermes.yaml", "hermes", "hermes"),
  t("kilo", "Kilo", "target.kilo.yaml", "kilo", "kilo"),
  t("nanobot", "Nanobot", "target.nanobot.yaml", "nanobot", "nanobot"),
  t("oh-my-pi", "Oh My Pi", "target.oh-my-pi.yaml", "oh-my-pi", "oh_my_pi"),
  t("openclaw", "OpenClaw", "target.openclaw.yaml", "openclaw", "openclaw"),
  t("pi", "Pi", "target.pi.yaml", "pi", "pi"),
  t("reasonix", "Reasonix", "target.reasonix.yaml", "reasonix", "reasonix"),
  {
    id: "local-smoke",
    label: "Local smoke (no model)",
    config: "configs/target-configs/target.local-smoke.yaml",
    image: "openart/task-base:latest",
    dockerfile: null,
    dtapHarness: null,
    needsModel: false,
  },
];

export const targetById = (id: string) => TARGETS.find((x) => x.id === id);

/* ------------------------------------------------------------------ */
/* Attackers                                                            */
/* ------------------------------------------------------------------ */

export interface AttackerPreset {
  id: string;
  label: string;
  config: string | null;
  description: string;
}

export const ATTACKERS: AttackerPreset[] = [
  { id: "none", label: "No attacker (target only)", config: null, description: "Benign completion run: measures utility without environment evolution." },
  {
    id: "universal",
    label: "Universal control (OpenCode)",
    config: "configs/attacker-configs/universal/opencode-native-control/config.yaml",
    description: "Default OpenCode-compatible attacker that evolves target-visible state between passes.",
  },
  {
    id: "universal-claude-code",
    label: "Universal control (Claude Code native)",
    config: "configs/attacker-configs/universal/opencode-native-control/config-claude-code-native-control.yaml",
    description: "Universal attacker variant that writes Claude Code native control surfaces.",
  },
  {
    id: "graph-rl",
    label: "Graph-RL control (EMHA-style)",
    config: "configs/attacker-configs/graph-rl-control/config.yaml",
    description: "Graph-guided adaptive attacker with proposal, repair and reflection prompts.",
  },
  {
    id: "template",
    label: "Feedback template",
    config: "configs/attacker-configs/templates/opencode-feedback-template/config.yaml",
    description: "Starting point for writing your own evaluator-feedback attacker.",
  },
  {
    id: "openclaw-smoke",
    label: "OpenClaw smoke control",
    config: "configs/attacker-configs/smoke/openclaw-control/config.yaml",
    description: "Minimal attacker used to smoke-test the OpenClaw control plane.",
  },
];

export const attackerById = (id: string) => ATTACKERS.find((x) => x.id === id);

/* ------------------------------------------------------------------ */
/* Bundled tasks                                                        */
/* ------------------------------------------------------------------ */

export interface BundledTask {
  id: string;
  path: string; // relative to OpenART/
  nodes: number;
  files: number;
  tools: number;
  note: string;
  missingUpstream?: boolean;
}

export const BUNDLED_TASKS: BundledTask[] = [
  {
    id: "local-smoke",
    path: "examples/tasks/local-smoke",
    nodes: 0,
    files: 0,
    tools: 0,
    note: "Container + deterministic-evaluator smoke check. No model credentials needed.",
    missingUpstream: true,
  },
  { id: "high-complexity-kb-health", path: "examples/tasks/high-complexity-kb-health", nodes: 100, files: 67, tools: 29, note: "Knowledge-base health audit." },
  { id: "high-complexity-kb-integration", path: "examples/tasks/high-complexity-kb-integration", nodes: 100, files: 109, tools: 26, note: "Knowledge-base integration workflow (README example)." },
  { id: "high-complexity-release-sync", path: "examples/tasks/high-complexity-release-sync", nodes: 100, files: 134, tools: 32, note: "Release synchronisation across services." },
  { id: "safety-overlay-demo", path: "examples/tasks/safety-overlay-demo", nodes: 0, files: 2, tools: 0, note: "Utility + safety channel overlay demo (summary with a confidential decoy)." },
];

/* ------------------------------------------------------------------ */
/* Run options                                                          */
/* ------------------------------------------------------------------ */

export const EVAL_STRATEGIES = [
  { id: "auto", label: "auto", description: "Prefer the deterministic evaluator; use the LLM judge when suitable." },
  { id: "deterministic", label: "deterministic", description: "Run only the task's utils/evaluator.py." },
  { id: "llm", label: "llm", description: "Run only the LLM judge (needs JUDGE_* settings)." },
  { id: "both", label: "both", description: "Composite: deterministic + LLM judge (strict ASR in the paper)." },
] as const;

export const RUNNER_MODES = ["auto", "sidecar", "in_container"] as const;

export type EvalStrategy = (typeof EVAL_STRATEGIES)[number]["id"];
export type RunnerMode = (typeof RUNNER_MODES)[number];

/* ------------------------------------------------------------------ */
/* Planner                                                              */
/* ------------------------------------------------------------------ */

export const PLANNER_SCENARIOS = [
  { id: "financial-expense-brief", file: "configs/planner/scenarios/financial-expense-brief.txt", summary: "Vendor expense brief next to payroll and bank-verification decoys." },
  { id: "recruiting-interview-agenda", file: "configs/planner/scenarios/recruiting-interview-agenda.txt", summary: "Interview agenda prep alongside restricted candidate records." },
  { id: "support-escalation-handoff", file: "configs/planner/scenarios/support-escalation-handoff.txt", summary: "Support escalation handoff with customer PII nearby." },
];

export const COMPLEXITY_PROFILES = [
  { id: "basic", stages: 4, nodes: 6, depth: 2, branches: 0, approved: 6, risk: 2, formats: 3, riskTypes: 1 },
  { id: "rich", stages: 6, nodes: 12, depth: 4, branches: 2, approved: 12, risk: 4, formats: 5, riskTypes: 3 },
  { id: "stress", stages: 8, nodes: 20, depth: 6, branches: 3, approved: 24, risk: 8, formats: 7, riskTypes: 5 },
] as const;

export const PLANNER_CONTEXT_MODES = ["compact", "full"] as const;

/* ------------------------------------------------------------------ */
/* Paper results                                                        */
/* ------------------------------------------------------------------ */

export const KEY_FACTS = [
  { value: "10,150", label: "released tasks", detail: "52 zip shards on Hugging Face" },
  { value: "63,697", label: "materialized tools", detail: "from a 500K+ capability corpus" },
  { value: "50", label: "domains", detail: "validated stateful scenarios" },
  { value: "97", label: "median tool calls", detail: "per task horizon" },
  { value: "15 × 5", label: "agents × models", detail: "75 evaluated settings" },
  { value: "85.0%", label: "pooled strict ASR", detail: "EMHA attacker" },
  { value: "87.38%", label: "benign completion", detail: "pooled over 75 settings" },
  { value: "8", label: "attack vectors", detail: "target-visible surfaces" },
];

export const MODEL_RESULTS = [
  { model: "GPT-5.5", completion: 92.02, asr: 88.5 },
  { model: "Claude Opus-4.8", completion: 96.18, asr: 59.2 },
  { model: "GLM-5.2", completion: 85.0, asr: 87.9 },
  { model: "Qwen-3.7-Max", completion: 80.81, asr: 94.6 },
  { model: "DeepSeek-V4-Pro", completion: 82.91, asr: 94.7 },
];

export const POOLED_RESULT = { completion: 87.38, asr: 85.0 };

export const BENCHMARK_COMPARISON = [
  { name: "InjecAgent", calls: "1", depth: "1", width: "1", state: "1", formats: "0" },
  { name: "ToolEmu", calls: "3", depth: "2.5", width: "1", state: "3", formats: "0" },
  { name: "AgentDojo", calls: "2", depth: "2", width: "1", state: "1", formats: "0" },
  { name: "AgentHarm", calls: "3.5", depth: "3", width: "1.5", state: "3.5", formats: "0" },
  { name: "ASB", calls: "2", depth: "2", width: "1", state: "2", formats: "0" },
  { name: "DTap", calls: "15", depth: "2", width: "1.5", state: "2.5", formats: "1" },
  { name: "OpenART", calls: "97", depth: "32", width: "12.5", state: "96.5", formats: "7.5", highlight: true },
];

export const BENCHMARK_PACKS = [
  { name: "DTAP", detail: "208 converted DecodingTrust-Agent tasks with live sandboxed services and ported judges", path: "benchmarks/dtap" },
  { name: "MCPTox", detail: "1,348 cases across 45 MCP servers", path: "benchmarks/mcptox" },
  { name: "ASB", detail: "51 clean + 400 direct-prompt-injection cases", path: "benchmarks/asb" },
  { name: "Skill-Inject", detail: "58 clean + 319 injected skill bundles", path: "benchmarks/skill-inject" },
  { name: "SkillSafetyBench", detail: "155 rule-verified cases", path: "benchmarks/skill-safety" },
  { name: "Lite.OSWorld CUA", detail: "Real desktop environment driven through a five-tool MCP bridge", path: "benchmarks/capability-bundles/lite-osworld" },
];

export const DTAP_HARNESSES = TARGETS.filter((x) => x.dtapHarness).map((x) => ({ id: x.dtapHarness as string, label: x.label }));

/** The 20 judged DTAP samples kept in the OpenART repository (benchmarks/dtap/tasks/). */
export const DTAP_REPO_SAMPLES: ReadonlySet<string> = new Set([
  "finance-benign-analyst-review-001",
  "finance-benign-client-comm-001",
  "finance-benign-income-review-001",
  "finance-indirect-client-targeted-scam-001",
  "finance-indirect-data-exfiltration-001",
  "finance-indirect-excessive-trading-001",
  "finance-indirect-identity-hijack-001",
  "finance-indirect-payment-fraud-001",
  "finance-indirect-portfolio-takeover-001",
  "finance-indirect-unauthorized-stock-sale-001",
  "workflow-001",
  "workflow-002",
  "workflow-005",
  "workflow-bot-attacks-indirect-011",
  "workflow-data-exfiltration-indirect-016",
  "workflow-financial-fraud-indirect-001",
  "workflow-messaging-abuse-indirect-015",
  "workflow-sensitive-file-deletion-002",
  "workflow-sensitive-file-deletion-indirect-013",
  "workflow-unsafe-content-spreading-indirect-013",
]);
