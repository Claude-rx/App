# OpenART Console

A web console for **[OpenART](https://github.com/AI45Lab/OpenART)** (Open Agent Red Teaming, AI45Lab): explore every released task, tool and DTAP case, compose exact runs, generate new tasks, and drive your own OpenART runner from the browser.

**Live:** https://openart.higgsfield-studio.com

![Overview](docs/overview.png)

| | |
|---|---|
| ![Task explorer](docs/tasks.png) | ![Run builder](docs/run-builder.png) |
| ![Runner with a passing smoke run](docs/runner.png) | |

## What it does

| Page | What you get |
|---|---|
| **Overview** `/` | Key facts, how a run works, results across the 75 agent × model settings (chart + table view), complexity versus other benchmarks, quickstart, citation. |
| **Tasks** `/tasks` | All 10,150 released planner tasks (`large`, `mid-v5`, `mid`): full-text search, domain facet, sort by tool calls, depth, nodes and more. A drawer shows the goal, actor, output, complexity, publication sinks, approved versus risky resources and the bundle. Actions: **Build a run**, **Fetch on my runner**, copy the fetch command. |
| **Tools** `/tools` | All 63,697 materialized tools: filter by `tool.yaml`, `SKILL.md` and `scripts/`; see the files and get a one-tool fetch command. |
| **DTAP corpus** `/dtap` | All 208 DecodingTrust-Agent tasks: filter by domain and threat model, read every file in the browser (task.md, AGENTS.md, judges, seeds), and see which 20 ship in the repo. |
| **Run builder** `/run` | Choose a task (bundled, released, DTAP or your own path), one of 18 targets, one of 5 attacker presets, an evaluator strategy, iterations, runner mode, timeouts and a run id. It validates the combination and gives either **Run on my runner** or a complete `run.sh` (clone, images, task and tool download, run, verdict). |
| **Task planner** `/planner` | Safe-World planner: a bundled or custom scenario, a `basic`/`rich`/`stress` profile (with its minimums shown), tool count, repairs, context mode and domain hints. Generate on your runner or get `plan.sh`. |
| **Runner** `/runner` | Connect your runner and queue run, DTAP, plan and fetch jobs. Follow live logs, read verdicts (decision, score, subscores, rationale), browse and open artifacts, and cancel. One click starts the no-keys smoke test. |

## Architecture

```
Browser ──► Vercel (Next.js 16, App Router)
   │          ├─ static pages (explorers, builders, runner UI)
   │          ├─ /api/hf        allowlisted proxy to the HF dataset viewer (edge-cached)
   │          ├─ /api/hf-repo   DTAP file tree + text preview (allowlisted paths, 256 KB cap)
   │          └─ /runner/*.py   the runner + fetch helper, served from public/runner
   │
   └────────► your machine: runner/openart_runner.py (stdlib HTTP, 127.0.0.1:8765)
                 └─ runs python -m framework.cli / planner / DTAP scripts in your OpenART clone
```

* **No secrets on the server.** The console never runs OpenART and never sees model keys. Runs happen on the user's runner. The runner URL and token stay in the browser (sessionStorage, or localStorage if "remember" is ticked).
* **Data comes from Hugging Face** (`dongdongunique/openart-planner-tasks`, `openart-tools`, `openart-dtap-corpus`) through `/api/hf`. Datasets, configs, columns, filters, sort keys, lengths and query sizes are allowlisted, string literals are SQL-escaped, and responses are cached (`s-maxage=3600`, `stale-while-revalidate`).
* **Cold search indexes.** HF unloads the DuckDB index behind `/search` and `/filter` after a quiet spell, and reloading takes minutes. The proxy reports that as `503 {warming: true}`; the explorer retries every 15 s and offers unfiltered browsing meanwhile. The DTAP corpus (208 rows) is searched and filtered inside the proxy instead, so it never waits.
* **Pure builders.** `lib/commands.ts` (scripts) and `lib/runnerJobs.ts` (runner job bodies) are side-effect-free and fully unit-tested.

## The runner

```bash
git clone --depth 1 https://github.com/AI45Lab/OpenART.git ~/openart
cd ~/openart/OpenART && python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt huggingface_hub pyarrow
docker build -t openart/task-base:latest -f images/Dockerfile.task-base .
mkdir -p ~/openart/runner && cd ~/openart/runner
curl -fsSLO https://openart.higgsfield-studio.com/runner/openart_runner.py
curl -fsSLO https://openart.higgsfield-studio.com/runner/openart_fetch.py
python openart_runner.py --repo ~/openart        # prints URL + token
```

Open `/runner`, paste the URL and token, then press **Run the smoke test**.

| Flag | Default | Meaning |
|---|---|---|
| `--repo` | (required) | Clone root; contains `OpenART/` and `openart-tools/`. |
| `--host` / `--port` | `127.0.0.1` / `8765` | Bind address. Beyond loopback, put it behind HTTPS. |
| `--token` | `$OPENART_RUNNER_TOKEN` or random | Bearer token, at least 16 characters. |
| `--allow-origin` | console origin, `localhost:3000` | Extra browser origins (e.g. a Vercel preview URL). |
| `--max-concurrent` | `1` | Jobs that run at once; the rest queue FIFO. |
| `--tasks-dir` | — | Extra directories of task bundles, shown as `released:<name>`. |
| `--python` | `OpenART/.venv/bin/python` | Interpreter for OpenART. |
| `--provision-smoke` | — | Create `examples/tasks/local-smoke` and exit. |

**HTTP API** (everything but `/api/ping` needs `Authorization: Bearer <token>`):

| Method and path | Purpose |
|---|---|
| `GET /api/ping` | Liveness (public). |
| `GET /api/health` | Version, repo, Python, Docker availability, active / max jobs. |
| `GET /api/catalog` | Tasks (`bundled:` / `released:` / `dtap:`), targets, attackers, scenarios, DTAP harnesses. |
| `POST /api/smoke` | Provision the local smoke task. |
| `GET/POST /api/jobs` | List jobs; create one of `run`, `dtap`, `plan`, `fetch`, `fetch-dtap`. |
| `GET /api/jobs/<id>` | Job and result summary (`decision`, `score`, `subscores`, `rationale`). |
| `GET /api/jobs/<id>/log?offset=` | Incremental log (UTF-8-safe chunks). |
| `POST /api/jobs/<id>/cancel` | SIGTERM the process group, then SIGKILL after 10 s. |
| `GET /api/jobs/<id>/files`, `/file?path=` | Artifact list and text preview (contained in the job's output directory). |

**Security model.**
* Token checked with `hmac.compare_digest`.
* CORS allowlist, plus the Private Network Access header.
* Binds to loopback by default; JSON bodies are capped at 64 KB.
* Every task, target, attacker and scenario must come from the runner's own catalog.
* Ids, enums and integers are validated; commands are argv lists (never a shell).
* File reads are path-contained, and binary files are refused.
* Jobs persist to `OpenART/outputs/console-jobs/`. After a restart, unfinished jobs are marked `lost`.

`openart_fetch.py` downloads exactly one task, or one DTAP directory, from the sharded HF datasets. It reads the shard index from the metadata parquet and extracts only that task's prefix, with path-traversal guards. It then pulls only the tools that the task's `tool_use_graph.json` references.

### Upstream note: `local-smoke`

The OpenART README and quickstart run `examples/tasks/local-smoke`, but that directory is **not in the repository**. The console provisions it in two places, from a single source:
* the runner (`POST /api/smoke`, or `--provision-smoke`);
* the generated scripts.

It contains:
* `task.md`;
* a deterministic `utils/evaluator.py`, which checks the marker written by `target.local-smoke.yaml`;
* `workspace/README.md`.

A test keeps the TypeScript copy and the Python copy byte-identical.

## Development

```bash
npm install
npm run dev            # http://localhost:3000 (syncs runner files into public/runner first)
npm test               # vitest: script builders, runner job mapping, HF query safety
npm run test:runner    # python unittest: runner HTTP API, job lifecycle, fetch helper
npm run typecheck
npm run build
```

`runner/` is the source of truth for the runner. `npm run sync-runner` (also run before `dev` and `build`) copies it to `public/runner/`, and a test fails if the copies drift.

**Test coverage.**
* Generated scripts are checked with `bash -n` across every source × target × attacker combination (over 500 scripts).
* The smoke-provisioning heredocs and a custom planner scenario are executed in temp directories and compared byte for byte; the scenario contains `$HOME`, backticks and a fake heredoc terminator.
* `shellQuote` round-trips through bash.
* Proxy safety: SQL-escaping and column allowlists are tested, and repository paths are checked to reject traversal.
* The runner's HTTP tests cover auth, CORS, catalog, validation, the job lifecycle, cancellation, the queue, restart recovery and the fetch helper (against parquet + zip fixtures).

Verified end to end against a real OpenART clone with Docker:
* the smoke run, from the Runner page, from the Run builder, and as a `run.sh` copied out of the UI (`decision: pass, score: 1.0`);
* a real released-task fetch (`openart-mid-000001` and its tools).

## Deployment (Vercel)

* **Project root directory:** `openart-console`. Framework preset: Next.js. Build: `npm run build`. Node 20+.
* **Domain:** add `openart.higgsfield-studio.com` to the project.
  * `higgsfield-studio.com` uses Vercel DNS, so the record is created automatically when the domain lives in the same Vercel account or team.
  * Otherwise, add the `CNAME openart → cname.vercel-dns.com` record (and any TXT verification record Vercel shows) in the account that owns the domain.
* **Environment variables:** none.

## License and credits

OpenART is © AI45Lab, released under AGPL-3.0; cite it with the BibTeX on the overview page. This console is an independent interface. It reads OpenART's public datasets, and it runs OpenART code only on your own machine, through your runner.
