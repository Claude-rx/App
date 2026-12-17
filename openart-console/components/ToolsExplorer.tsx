"use client";

import { toolFetchCommand } from "@/lib/commands";
import { asStringList, datasetFileLink, formatBytes } from "@/lib/hf";
import DatasetExplorer, { type Row } from "./DatasetExplorer";
import { CodeBlock, fmtInt } from "./ui";

const FLAGS: [string, string][] = [
  ["has_skill_md", "SKILL.md"],
  ["has_tool_yaml", "tool.yaml"],
  ["has_scripts_dir", "scripts/"],
  ["has_readme", "README"],
  ["has_requirements", "requirements"],
  ["has_package_json", "package.json"],
  ["has_references_dir", "references/"],
  ["has_assets_dir", "assets/"],
];

function kindOf(row: Row): { label: string; cls: string } {
  if (row.has_tool_yaml) return { label: "runnable wrapper", cls: "accent" };
  if (row.has_skill_md) return { label: "guide / skill", cls: "violet" };
  return { label: "files", cls: "" };
}

function ToolDetail({ row }: { row: Row }) {
  const id = String(row.tool_id);
  return (
    <>
      <div className="kv">
        <div><div className="k">Files</div><div className="v">{fmtInt(row.file_count as number)}</div></div>
        <div><div className="k">Content size</div><div className="v">{formatBytes(row.content_size_bytes as number)}</div></div>
        <div><div className="k">Secret markers</div><div className="v">{fmtInt(row.secret_marker_count as number)}</div></div>
        <div><div className="k">Shard size</div><div className="v">{formatBytes(row.bundle_size_bytes as number)}</div></div>
      </div>
      <section>
        <div className="label" style={{ marginBottom: 8 }}>Ships</div>
        <div className="chips">
          {FLAGS.map(([k, label]) => (
            <span key={k} className={`badge ${row[k] ? "good" : ""}`} style={row[k] ? undefined : { opacity: 0.45 }}>
              {row[k] ? "✓" : "–"} {label}
            </span>
          ))}
        </div>
      </section>
      <section>
        <div className="label" style={{ marginBottom: 8 }}>Top-level files</div>
        <div className="chips">
          {asStringList(row.top_level_files).map((f) => (
            <span key={f} className="badge mono">{f}</span>
          ))}
        </div>
      </section>
      <section>
        <div className="label" style={{ marginBottom: 8 }}>How runs use it</div>
        <p className="muted small">
          A task selects this tool when its <code>tool_use_graph.json</code> names <code>{id}</code>. OpenART then loads <code>openart-tools/{id}/</code>, stages its declared
          source files, and exposes it to the target agent{row.has_tool_yaml ? " as a command wrapper" : " as guide text"}. Fetching a released task through the console pulls
          the tools it needs automatically.
        </p>
      </section>
      <section>
        <div className="label" style={{ marginBottom: 8 }}>Add it to your tool store</div>
        <CodeBlock code={toolFetchCommand(id, String(row.bundle_path), String(row.bundle_member_prefix))} title="bash" />
      </section>
      <section>
        <table>
          <tbody>
            <tr><td className="muted">Shard</td><td><a className="mono" href={datasetFileLink("tools", String(row.bundle_path))} target="_blank" rel="noreferrer">{String(row.bundle_path)} ↗</a></td></tr>
            <tr><td className="muted">Member prefix</td><td className="mono">{String(row.bundle_member_prefix)}</td></tr>
            <tr><td className="muted">Content sha256</td><td className="mono" style={{ wordBreak: "break-all" }}>{String(row.content_sha256)}</td></tr>
          </tbody>
        </table>
      </section>
    </>
  );
}

export default function ToolsExplorer() {
  return (
    <DatasetExplorer
      ds="tools"
      idKey="tool_id"
      searchPlaceholder="Search tool names… e.g. slack, sql_queries, pdf, jira"
      facets={[
        { col: "has_tool_yaml", label: "tool.yaml", kind: "bool" },
        { col: "has_skill_md", label: "SKILL.md", kind: "bool" },
        { col: "has_scripts_dir", label: "scripts/", kind: "bool" },
      ]}
      sorts={[
        { col: "file_count", label: "Files" },
        { col: "content_size_bytes", label: "Content size" },
      ]}
      columns={[
        { key: "tool_id", label: "Tool", render: (r) => <span className="mono" style={{ wordBreak: "break-all" }}>{String(r.tool_id)}</span> },
        {
          key: "kind",
          label: "Kind",
          width: 150,
          render: (r) => {
            const k = kindOf(r);
            return <span className={`badge ${k.cls}`}>{k.label}</span>;
          },
        },
        { key: "file_count", label: "Files", num: true },
        { key: "content_size_bytes", label: "Size", num: true, render: (r) => formatBytes(r.content_size_bytes as number) },
      ]}
      detailTitle={(r) => <span className="mono">{String(r.tool_id)}</span>}
      detailSubtitle={(r) => {
        const k = kindOf(r);
        return <span className={`badge ${k.cls}`}>{k.label}</span>;
      }}
      renderDetail={(row) => <ToolDetail row={row} />}
    />
  );
}
