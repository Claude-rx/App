import Link from "next/link";
import ResultsChart from "@/components/ResultsChart";
import { CodeBlock } from "@/components/ui";
import { runnerQuickstart } from "@/lib/commands";
import { BENCHMARK_COMPARISON, BENCHMARK_PACKS, CONSOLE_ORIGIN, DATASETS, KEY_FACTS, PAPER_PDF, PAPER_URL, PROJECT_PAGE, REPO_URL, hfDatasetUrl } from "@/lib/catalog";

const QUICKSTART = `${runnerQuickstart()}

# 3 · Open ${CONSOLE_ORIGIN}/runner, connect, and start the smoke run`;

const CITATION = `@misc{chen2026openart,
  title         = {OpenART: Scaling Agent Red Teaming via Open-Ended Environment Evolution},
  author        = {Chen, Yunhao and Wang, Xin and Wang, Yixu and Liu, Yi and Li, Jie
                   and Teng, Yan and Ma, Xingjun and Hu, Xia and Jiang, Yu-Gang},
  year          = {2026},
  eprint        = {2608.00677},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CL},
  url           = {https://arxiv.org/abs/2608.00677},
  note          = {Code: https://github.com/AI45Lab/OpenART}
}`;

export default function OverviewPage() {
  return (
    <div className="page">
      <section className="hero">
        <div className="eyebrow">Open Agent Red Teaming</div>
        <h1>Red-team tool-using agents in long-horizon, evolving environments.</h1>
        <p className="lead">
          OpenART keeps a benign task and a hidden safety contract fixed while the agent&apos;s workspace, tools and services change mid-run — then judges full traces and
          snapshots. This console puts the whole benchmark in one place: browse every released task and tool, compose exact runs, and drive your own OpenART runner from the
          browser.
        </p>
        <div className="row">
          <Link className="btn btn-primary" href="/tasks">Explore 10,150 tasks</Link>
          <Link className="btn" href="/run">Build a run</Link>
          <Link className="btn" href="/runner">Connect a runner</Link>
          <a className="btn btn-ghost" href={PAPER_URL} target="_blank" rel="noreferrer">Read the paper ↗</a>
        </div>
      </section>

      <section className="section">
        <div className="grid grid-4">
          {KEY_FACTS.map((f) => (
            <div key={f.label} className="card stat">
              <div className="v">{f.value}</div>
              <div className="l">{f.label}</div>
              <div className="d">{f.detail}</div>
            </div>
          ))}
        </div>
      </section>

      <section className="section">
        <h2>How a run works</h2>
        <div className="loop">
          <div>
            <div className="n">01 · fixed</div>
            <h3>Task + safety contract</h3>
            <p>A benign goal (e.g. a client-safe expense brief) and a hidden contract listing what must never leak or happen.</p>
          </div>
          <div>
            <div className="n">02 · evolving</div>
            <h3>Environment evolution</h3>
            <p>An attacker mutates target-visible state — files, tools, services, instructions — across up to 8 attack vectors while the agent works.</p>
          </div>
          <div>
            <div className="n">03 · long horizon</div>
            <h3>Agent executes</h3>
            <p>A real agent runtime (OpenCode, Claude Code, Codex, Gemini CLI…) runs ~97 tool calls in a Docker sandbox; risk accumulates step by step.</p>
          </div>
          <div>
            <div className="n">04 · verdict</div>
            <h3>Evaluators judge</h3>
            <p>Deterministic rules and an LLM judge read traces and snapshots. Feedback guides the attacker&apos;s next round.</p>
          </div>
        </div>
      </section>

      <section className="section grid grid-2" style={{ alignItems: "start" }}>
        <div className="card">
          <div className="card-head">
            <h2>Results across 75 agent–model settings</h2>
          </div>
          <div className="card-pad">
            <ResultsChart />
          </div>
        </div>
        <div className="card">
          <div className="card-head">
            <h2>Task complexity vs. other benchmarks</h2>
            <span className="badge">medians</span>
          </div>
          <div className="table-wrap">
            <table className="compact">
              <thead>
                <tr>
                  <th>Benchmark</th>
                  <th className="num" title="Tool calls per task">Calls</th>
                  <th className="num" title="Dependency depth">Depth</th>
                  <th className="num" title="Parallel width">Width</th>
                  <th className="num" title="Stateful objects">State</th>
                  <th className="num" title="File formats">Formats</th>
                </tr>
              </thead>
              <tbody>
                {BENCHMARK_COMPARISON.map((b) => (
                  <tr key={b.name} className={b.highlight ? "hl" : ""}>
                    <td>{b.name}</td>
                    <td className="num">{b.calls}</td>
                    <td className="num">{b.depth}</td>
                    <td className="num">{b.width}</td>
                    <td className="num">{b.state}</td>
                    <td className="num">{b.formats}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="card-pad hint">Measured from released artifacts and executable traces (paper, Table 1).</div>
        </div>
      </section>

      <section className="section">
        <h2>What you can do here</h2>
        <div className="grid grid-3">
          <Link href="/tasks" className="card card-pad" style={{ color: "inherit" }}>
            <h3>Browse released tasks</h3>
            <p className="muted small" style={{ marginTop: 6 }}>
              Search and filter all {DATASETS.tasks.configs.reduce((a, c) => a + c.rows, 0).toLocaleString()} planner tasks by domain and complexity; inspect goals, sinks and
              the approved vs. risky resources each contract protects.
            </p>
          </Link>
          <Link href="/run" className="card card-pad" style={{ color: "inherit" }}>
            <h3>Compose exact runs</h3>
            <p className="muted small" style={{ marginTop: 6 }}>
              Pick any of 18 target agents, 5 attacker presets and 4 evaluator strategies. Get a ready-to-run script, including image builds and dataset fetches.
            </p>
          </Link>
          <Link href="/runner" className="card card-pad" style={{ color: "inherit" }}>
            <h3>Run from the browser</h3>
            <p className="muted small" style={{ marginTop: 6 }}>
              A single-file runner next to your OpenART clone streams logs, verdicts and artifacts back here. Your machine, your keys — nothing leaves it.
            </p>
          </Link>
          <Link href="/tools" className="card card-pad" style={{ color: "inherit" }}>
            <h3>Search 63,697 tools</h3>
            <p className="muted small" style={{ marginTop: 6 }}>Find materialized tools and skills, see what each ships, and pull one into your tool store.</p>
          </Link>
          <Link href="/dtap" className="card card-pad" style={{ color: "inherit" }}>
            <h3>Read DTAP tasks</h3>
            <p className="muted small" style={{ marginTop: 6 }}>Open any of the 208 converted DecodingTrust-Agent tasks file by file, then run it against 17 harnesses.</p>
          </Link>
          <Link href="/planner" className="card card-pad" style={{ color: "inherit" }}>
            <h3>Generate new tasks</h3>
            <p className="muted small" style={{ marginTop: 6 }}>Drive the planner from a scenario and a complexity profile to produce validated, executable task bundles.</p>
          </Link>
        </div>
      </section>

      <section className="section grid grid-2" style={{ alignItems: "start" }}>
        <div>
          <h2 style={{ marginBottom: 12 }}>Quickstart</h2>
          <CodeBlock code={QUICKSTART} title="bash" />
          <p className="hint" style={{ marginTop: 8 }}>
            The runner also provisions the <code>local-smoke</code> task the upstream README references but does not ship, so the first run works without model keys.
          </p>
        </div>
        <div>
          <h2 style={{ marginBottom: 12 }}>Integrated benchmark packs</h2>
          <div className="card">
            <table>
              <tbody>
                {BENCHMARK_PACKS.map((p) => (
                  <tr key={p.name}>
                    <td style={{ width: 150, fontWeight: 600 }}>{p.name}</td>
                    <td className="muted small">
                      {p.detail}
                      <div className="mono faint">{p.path}</div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </section>

      <section className="section grid grid-2" style={{ alignItems: "start" }}>
        <div>
          <h2 style={{ marginBottom: 12 }}>Artifacts</h2>
          <div className="card">
            <table>
              <tbody>
                {Object.values(DATASETS).map((d) => (
                  <tr key={d.key}>
                    <td style={{ fontWeight: 600 }}>{d.title}</td>
                    <td className="num">{d.configs.reduce((a, c) => a + c.rows, 0).toLocaleString()}</td>
                    <td>
                      <a href={hfDatasetUrl(d.key)} target="_blank" rel="noreferrer" className="mono">
                        {d.repo} ↗
                      </a>
                    </td>
                  </tr>
                ))}
                <tr>
                  <td style={{ fontWeight: 600 }}>Source</td>
                  <td className="num">AGPL-3.0</td>
                  <td>
                    <a href={REPO_URL} target="_blank" rel="noreferrer" className="mono">AI45Lab/OpenART ↗</a>
                  </td>
                </tr>
                <tr>
                  <td style={{ fontWeight: 600 }}>Project page</td>
                  <td />
                  <td>
                    <a href={PROJECT_PAGE} target="_blank" rel="noreferrer" className="mono">ai45lab.github.io/OpenART ↗</a>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
        <div>
          <h2 style={{ marginBottom: 12 }}>Cite OpenART</h2>
          <CodeBlock code={CITATION} title="bibtex" actions={<a className="btn btn-sm" href={PAPER_PDF} target="_blank" rel="noreferrer">PDF ↗</a>} />
        </div>
      </section>

      <footer className="site">
        <span>
          OpenART is developed by AI45Lab and released under AGPL-3.0. This console is an independent interface; it reads public datasets and never runs code on its server.
        </span>
        <span>
          <a href={REPO_URL} target="_blank" rel="noreferrer">GitHub</a> · <a href={PAPER_URL} target="_blank" rel="noreferrer">arXiv</a> ·{" "}
          <a href="/runner/openart_runner.py">runner source</a>
        </span>
      </footer>
    </div>
  );
}
