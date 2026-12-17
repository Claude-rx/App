import { describe, expect, it } from "vitest";
import { DATASETS } from "@/lib/catalog";
import {
  QueryError,
  applyLocalQuery,
  asResourceClasses,
  asStringList,
  buildUpstreamUrl,
  buildWhere,
  chooseEndpoint,
  consoleApiUrl,
  formatBytes,
  parseJsonish,
  parseQuery,
  repoFileUrl,
  repoTreeUrl,
  sqlString,
  validateRepoPath,
  type HfQuery,
} from "@/lib/hf";

const u = (s: string) => new URL(s);

describe("where clauses", () => {
  it("escapes string literals", () => {
    expect(sqlString("o'brien")).toBe("'o''brien'");
    expect(buildWhere("tasks", { domain: "x' OR 1=1 --" })).toBe(`"domain"='x'' OR 1=1 --'`);
  });
  it("accepts only allowlisted columns", () => {
    expect(() => buildWhere("tasks", { "domain\"; DROP": "x" })).toThrow(QueryError);
    expect(() => buildWhere("tools", { name: "x" })).toThrow(/not filterable/);
    expect(() => buildWhere("tasks", {}, { benign_goal: 3 })).toThrow(/not rangeable/);
  });
  it("types booleans and numbers strictly", () => {
    expect(buildWhere("tools", { has_tool_yaml: "true" })).toBe(`"has_tool_yaml"=true`);
    expect(() => buildWhere("tools", { has_tool_yaml: "1 OR 1=1" })).toThrow(/true or false/);
    expect(() => buildWhere("tasks", {}, { distinct_tool_count: Number.NaN })).toThrow(/lower bound/);
    expect(() => buildWhere("tasks", {}, { distinct_tool_count: -1 })).toThrow(/lower bound/);
  });
  it("skips empty values and joins with AND", () => {
    expect(buildWhere("dtap", { domain: "finance", threat_model: "", judges_ported: "true" })).toBe(`"domain"='finance' AND "judges_ported"=true`);
  });
});

describe("upstream URLs", () => {
  const base: HfQuery = { ds: "tasks", config: "mid", ep: "rows", offset: 0, length: 25 };
  it("targets the dataset viewer with the right dataset/config", () => {
    const url = u(buildUpstreamUrl(base));
    expect(url.origin).toBe("https://datasets-server.huggingface.co");
    expect(url.pathname).toBe("/rows");
    expect(url.searchParams.get("dataset")).toBe(DATASETS.tasks.repo);
    expect(url.searchParams.get("split")).toBe("train");
  });
  it("validates config, paging and endpoint", () => {
    expect(() => buildUpstreamUrl({ ...base, config: "huge" })).toThrow(/unknown config/);
    expect(() => buildUpstreamUrl({ ...base, length: 101 })).toThrow(/length/);
    expect(() => buildUpstreamUrl({ ...base, offset: -1 })).toThrow(/offset/);
    expect(() => buildUpstreamUrl({ ...base, ep: "admin" as never })).toThrow(/endpoint/);
    expect(() => buildUpstreamUrl({ ...base, ds: "secrets" as never })).toThrow(/dataset/);
  });
  it("builds search with where and orderby", () => {
    const url = u(buildUpstreamUrl({ ...base, ep: "search", q: "invoice", eq: { domain: "finance" }, sort: "distinct_tool_count", dir: "asc" }));
    expect(url.pathname).toBe("/search");
    expect(url.searchParams.get("query")).toBe("invoice");
    expect(url.searchParams.get("where")).toBe(`"domain"='finance'`);
    expect(url.searchParams.get("orderby")).toBe(`"distinct_tool_count" ASC`);
  });
  it("rejects empty and oversized searches and unsortable columns", () => {
    expect(() => buildUpstreamUrl({ ...base, ep: "search", q: "  " })).toThrow(/needs a query/);
    expect(() => buildUpstreamUrl({ ...base, ep: "search", q: "x".repeat(201) })).toThrow(/too long/);
    expect(() => buildUpstreamUrl({ ...base, ep: "filter", sort: "task_id" })).toThrow(/not sortable/);
  });
  it("falls back to /rows for a filter with nothing to filter", () => {
    expect(u(buildUpstreamUrl({ ...base, ep: "filter" })).pathname).toBe("/rows");
    expect(u(buildUpstreamUrl({ ...base, ep: "filter", eq: { domain: "finance" } })).pathname).toBe("/filter");
  });
  it("supports size and statistics", () => {
    expect(u(buildUpstreamUrl({ ds: "tools", config: "tools", ep: "size" })).pathname).toBe("/size");
    expect(u(buildUpstreamUrl({ ds: "dtap", config: "tasks", ep: "statistics" })).searchParams.get("split")).toBe("train");
  });
  it("picks the endpoint from UI state", () => {
    expect(chooseEndpoint("q", false)).toBe("search");
    expect(chooseEndpoint("", true)).toBe("filter");
    expect(chooseEndpoint(undefined, false)).toBe("rows");
  });
});

describe("console API round trip", () => {
  it("serialises and parses back to the same query", () => {
    const q: HfQuery = { ds: "tasks", config: "large", ep: "search", offset: 50, length: 25, q: "payroll", eq: { domain: "Finance" }, min: { distinct_tool_count: 10 }, sort: "external_tool_call_count", dir: "asc" };
    const url = new URL(consoleApiUrl(q), "https://x.test");
    expect(url.pathname).toBe("/api/hf");
    const back = parseQuery(url.searchParams);
    expect(back).toMatchObject({ ds: "tasks", config: "large", ep: "search", offset: 50, length: 25, q: "payroll", eq: { domain: "Finance" }, min: { distinct_tool_count: 10 }, sort: "external_tool_call_count", dir: "asc" });
    expect(() => buildUpstreamUrl(back)).not.toThrow();
  });
  it("rejects malformed numbers", () => {
    expect(() => parseQuery(new URLSearchParams("ds=tasks&offset=1e3"))).toThrow(/offset/);
    expect(() => parseQuery(new URLSearchParams("ds=tasks&min.distinct_tool_count=-3"))).toThrow(/min\./);
    expect(() => parseQuery(new URLSearchParams("ds=nope"))).toThrow(/unknown dataset/);
  });
});

describe("repository paths", () => {
  it("accepts DTAP files and folders", () => {
    expect(validateRepoPath("workflow-001/", { file: false })).toBe("workflow-001");
    expect(repoTreeUrl("dtap", "workflow-001")).toBe(`https://huggingface.co/api/datasets/${DATASETS.dtap.repo}/tree/main/workflow-001?recursive=true`);
    expect(repoFileUrl("dtap", "workflow-001/utils/evaluator.py")).toBe(`https://huggingface.co/datasets/${DATASETS.dtap.repo}/resolve/main/workflow-001/utils/evaluator.py`);
  });
  it("blocks traversal, absolute paths, odd characters and binaries", () => {
    for (const bad of ["../x", "a/../b", "/etc/passwd", "a//b", ".hidden/x.md", "a b.md", "a%2e%2e/b.md", "a?x=1", "", "x".repeat(301)]) {
      expect(() => validateRepoPath(bad, { file: false }), bad).toThrow(QueryError);
    }
    expect(() => validateRepoPath("workflow-001/data.parquet", { file: true })).toThrow(/text files/);
    expect(() => validateRepoPath("workflow-001/image.png", { file: true })).toThrow(/text files/);
  });
});

describe("row helpers", () => {
  it("parses JSON-ish columns", () => {
    expect(parseJsonish('["a","b"]')).toEqual(["a", "b"]);
    expect(parseJsonish("{bad")).toBe("{bad");
    expect(parseJsonish("")).toBeNull();
    expect(asStringList('["x", 2]')).toEqual(["x", "2"]);
    expect(asStringList("solo")).toEqual(["solo"]);
    expect(asStringList(null)).toEqual([]);
    expect(asResourceClasses('[{"class_name":"payroll"},{"nope":1}]')).toEqual([{ class_name: "payroll" }]);
  });
  it("formats bytes", () => {
    expect(formatBytes(512)).toBe("512 B");
    expect(formatBytes(1536)).toBe("1.5 KB");
    expect(formatBytes(4.2 * 1024 ** 3)).toBe("4.2 GB");
    expect(formatBytes(150 * 1024 ** 2)).toBe("150 MB");
    expect(formatBytes(undefined)).toBe("—");
  });
});

describe("applyLocalQuery (small datasets)", () => {
  const all = [
    { task_id: "workflow-001", domain: "workflow", threat_model: "benign", judges_ported: true, task_dir: "workflow-001/" },
    { task_id: "finance-indirect-payment-fraud-001", domain: "finance", threat_model: "malicious", judges_ported: true, task_dir: "finance-indirect-payment-fraud-001/" },
    { task_id: "workflow-data-exfiltration-indirect-016", domain: "workflow", threat_model: "malicious", judges_ported: true, task_dir: "workflow-data-exfiltration-indirect-016/" },
  ].map((row, row_idx) => ({ row_idx, row }));
  const q = (p: Partial<HfQuery>): HfQuery => ({ ds: "dtap", config: "tasks", ep: "search", offset: 0, length: 25, ...p });

  it("matches every search word, case-insensitively", () => {
    expect(applyLocalQuery(all, q({ q: "PAYMENT fraud" })).rows.map((r) => r.row_idx)).toEqual([1]);
    expect(applyLocalQuery(all, q({ q: "workflow" })).num_rows_total).toBe(2);
  });
  it("applies equality filters on strings and booleans", () => {
    expect(applyLocalQuery(all, q({ ep: "filter", eq: { threat_model: "malicious", domain: "workflow" } })).rows.map((r) => r.row_idx)).toEqual([2]);
    expect(applyLocalQuery(all, q({ ep: "filter", eq: { judges_ported: "true" } })).num_rows_total).toBe(3);
    expect(applyLocalQuery(all, q({ ep: "filter", eq: { judges_ported: "false" } })).num_rows_total).toBe(0);
  });
  it("pages and reports totals", () => {
    const r = applyLocalQuery(all, q({ ep: "filter", eq: { judges_ported: "true" }, offset: 1, length: 1 }));
    expect(r.rows.map((x) => x.row_idx)).toEqual([1]);
    expect(r.num_rows_total).toBe(3);
    expect(r.partial).toBe(false);
  });
  it("rejects columns outside the allowlist", () => {
    expect(() => applyLocalQuery(all, q({ eq: { task_dir: "x" } }))).toThrow(QueryError);
    expect(() => applyLocalQuery(all, q({ sort: "task_id" }))).toThrow(QueryError);
  });
});
