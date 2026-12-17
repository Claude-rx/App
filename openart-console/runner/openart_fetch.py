#!/usr/bin/env python3
"""Fetch OpenART artifacts from Hugging Face without cloning whole datasets.

Part of OpenART Console (https://openart.higgsfield-studio.com). Subcommands:

  task   Extract one released planner task (mid, mid-v5 or large) into a dir.
         Downloads only the metadata parquet(s) and the single zip shard that
         holds the task, then extracts just that task's members.
  tools  Read a task's tool_use_graph.json and extract every referenced tool
         that is missing from a tool store (default: the clone's openart-tools/).
  dtap   Download one DTAP corpus task directory.

Requires: huggingface_hub, pyarrow (``pip install huggingface_hub pyarrow``).
Every subcommand prints one JSON summary line on stdout.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from pathlib import Path, PurePosixPath
from typing import Any, Callable, Iterable

TASKS_REPO = "dongdongunique/openart-planner-tasks"
TOOLS_REPO = "dongdongunique/openart-tools"
DTAP_REPO = "dongdongunique/openart-dtap-corpus"

# The v1 and v5 mid exports both keep metadata under data/mid/.
METADATA_DIRS = {"mid": "data/mid", "mid-v5": "data/mid", "large": "data/large"}
TOOLS_METADATA = "data/tools/metadata-00000.parquet"
SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,159}$")

Downloader = Callable[[str, str], str]


def hf_downloader(cache_dir: str | None) -> Downloader:
    """Return fn(repo_id, filename) -> local path, backed by huggingface_hub."""
    try:
        from huggingface_hub import hf_hub_download
    except ImportError as exc:  # pragma: no cover - exercised only without the dep
        raise SystemExit("huggingface_hub is required: pip install huggingface_hub pyarrow") from exc

    def download(repo_id: str, filename: str) -> str:
        return hf_hub_download(repo_id=repo_id, filename=filename, repo_type="dataset", cache_dir=cache_dir)

    return download


def list_repo_files(repo_id: str, prefix: str) -> list[str]:
    from huggingface_hub import HfApi

    return [f for f in HfApi().list_repo_files(repo_id, repo_type="dataset") if f.startswith(prefix)]


def read_parquet_rows(path: str, columns: Iterable[str] | None = None) -> list[dict[str, Any]]:
    try:
        import pyarrow.parquet as pq
    except ImportError as exc:  # pragma: no cover
        raise SystemExit("pyarrow is required: pip install huggingface_hub pyarrow") from exc
    return pq.read_table(path, columns=list(columns) if columns else None).to_pylist()


def safe_member_target(out_dir: Path, member: str, prefix: str) -> Path | None:
    """Map a zip member under ``prefix`` to a path inside ``out_dir``; None if unsafe."""
    if not member.startswith(prefix) or member.endswith("/"):
        return None
    rel = PurePosixPath(member[len(prefix):])
    if rel.is_absolute() or any(part in ("", "..") for part in rel.parts):
        return None
    target = (out_dir / Path(*rel.parts)).resolve()
    root = out_dir.resolve()
    if target != root and root not in target.parents:
        return None
    return target


def extract_prefix(archive_path: str, prefix: str, out_dir: Path) -> int:
    prefix = prefix.rstrip("/") + "/"
    out_dir.mkdir(parents=True, exist_ok=True)
    count = 0
    with zipfile.ZipFile(archive_path) as archive:
        for info in archive.infolist():
            target = safe_member_target(out_dir, info.filename, prefix)
            if target is None:
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(info) as src, open(target, "wb") as dst:
                while chunk := src.read(1 << 20):
                    dst.write(chunk)
            count += 1
    return count


def tool_names_from_graph(graph: Any) -> set[str]:
    """Same traversal OpenART uses: every string value under a ``tool`` key."""
    names: set[str] = set()

    def visit(value: Any) -> None:
        if isinstance(value, dict):
            for key, child in value.items():
                if key == "tool" and isinstance(child, str) and child.strip():
                    names.add(child.strip())
                visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)

    visit(graph)
    return names


def fetch_task(config: str, task_id: str, out: Path, download: Downloader, metadata_files: list[str]) -> dict[str, Any]:
    if config not in METADATA_DIRS:
        raise SystemExit(f"unknown config {config!r}; expected one of {sorted(METADATA_DIRS)}")
    if not SAFE_ID.match(task_id):
        raise SystemExit(f"invalid task id {task_id!r}")
    match = None
    for meta in sorted(metadata_files):
        rows = read_parquet_rows(download(TASKS_REPO, meta), ["task_id", "bundle_path", "bundle_member_prefix", "bundle_size_bytes"])
        match = next((row for row in rows if row["task_id"] == task_id), None)
        if match:
            break
    if match is None:
        raise SystemExit(f"task not found in {config}: {task_id}")
    archive = download(TASKS_REPO, match["bundle_path"])
    files = extract_prefix(archive, match["bundle_member_prefix"], out)
    if not (out / "task.md").is_file():
        raise SystemExit(f"extracted {files} files but {out}/task.md is missing")
    return {"task_id": task_id, "config": config, "output_dir": str(out), "files": files, "bundle_path": match["bundle_path"]}


def fetch_tools(task_dir: Path, store: Path, download: Downloader) -> dict[str, Any]:
    graph_path = task_dir / "tool_use_graph.json"
    if not graph_path.is_file():
        return {"task_dir": str(task_dir), "referenced": 0, "fetched": [], "present": [], "unavailable": []}
    names = tool_names_from_graph(json.loads(graph_path.read_text(encoding="utf-8")))
    store.mkdir(parents=True, exist_ok=True)
    present = sorted(n for n in names if (store / n).is_dir())
    missing = sorted(n for n in names if n not in present)
    fetched: list[str] = []
    unavailable: list[str] = []
    if missing:
        rows = read_parquet_rows(download(TOOLS_REPO, TOOLS_METADATA), ["tool_id", "tool_dir_name", "bundle_path", "bundle_member_prefix"])
        by_name: dict[str, dict[str, Any]] = {}
        for row in rows:
            by_name.setdefault(row["tool_dir_name"], row)
            by_name.setdefault(row["tool_id"], row)
        per_bundle: dict[str, list[tuple[str, dict[str, Any]]]] = {}
        for name in missing:
            row = by_name.get(name)
            if row is None or not SAFE_ID.match(name):
                unavailable.append(name)  # built-in runtime tools (e.g. workspace.*) land here
                continue
            per_bundle.setdefault(row["bundle_path"], []).append((name, row))
        for bundle_path, items in sorted(per_bundle.items()):
            archive = download(TOOLS_REPO, bundle_path)
            for name, row in items:
                if extract_prefix(archive, row["bundle_member_prefix"], store / name):
                    fetched.append(name)
                else:
                    unavailable.append(name)
    return {"task_dir": str(task_dir), "store": str(store), "referenced": len(names), "present": present, "fetched": sorted(fetched), "unavailable": sorted(unavailable)}


def fetch_dtap(task_dir_name: str, out_root: Path, cache_dir: str | None) -> dict[str, Any]:
    if not SAFE_ID.match(task_dir_name):
        raise SystemExit(f"invalid DTAP task {task_dir_name!r}")
    from huggingface_hub import snapshot_download

    path = snapshot_download(repo_id=DTAP_REPO, repo_type="dataset", allow_patterns=[f"{task_dir_name}/*"], local_dir=str(out_root), cache_dir=cache_dir)
    task = Path(path) / task_dir_name
    if not (task / "task.md").is_file():
        raise SystemExit(f"DTAP task not found: {task_dir_name}")
    return {"task": task_dir_name, "output_dir": str(task)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--cache-dir", default=None, help="huggingface_hub cache dir (default: HF_HOME)")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_task = sub.add_parser("task", help="extract one released planner task")
    p_task.add_argument("--config", required=True, choices=sorted(METADATA_DIRS))
    p_task.add_argument("--task-id", required=True)
    p_task.add_argument("--out", required=True)
    p_tools = sub.add_parser("tools", help="fetch tools referenced by a task's tool_use_graph.json")
    p_tools.add_argument("--task", required=True)
    p_tools.add_argument("--store", required=True)
    p_dtap = sub.add_parser("dtap", help="download one DTAP corpus task")
    p_dtap.add_argument("--task", required=True)
    p_dtap.add_argument("--out", required=True)
    args = parser.parse_args(argv)

    if args.cmd == "task":
        download = hf_downloader(args.cache_dir)
        metadata = list_repo_files(TASKS_REPO, METADATA_DIRS[args.config] + "/")
        metadata = [m for m in metadata if m.endswith(".parquet")]
        summary = fetch_task(args.config, args.task_id, Path(args.out), download, metadata)
    elif args.cmd == "tools":
        summary = fetch_tools(Path(args.task), Path(args.store), hf_downloader(args.cache_dir))
    else:
        summary = fetch_dtap(args.task, Path(args.out), args.cache_dir)
    print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
