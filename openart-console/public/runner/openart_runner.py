#!/usr/bin/env python3
"""OpenART Console runner bridge.

A small, dependency-free HTTP service you run next to an OpenART clone on a
machine with Docker. The console at https://openart.higgsfield-studio.com
talks to it from your browser to start runs, generate tasks, fetch released
tasks and stream logs and verdicts back.

    python3 openart_runner.py --repo ~/openart            # prints a token
    # then open the console's Runner page, enter http://127.0.0.1:8765 + token

Design:
  * Binds to 127.0.0.1 by default. Every endpoint except CORS preflight and
    /api/ping needs ``Authorization: Bearer <token>``.
  * CORS is limited to the console origin and localhost dev servers.
  * Clients never send paths or commands: they pick tasks, targets,
    attackers and scenarios by id from /api/catalog, and every numeric or
    string option is validated. Commands run without a shell.
  * Jobs, logs and their metadata live under OpenART/outputs/console-jobs/.
"""
from __future__ import annotations

import argparse
import hmac
import json
import os
import re
import secrets
import signal
import subprocess
import sys
import threading
import time
from dataclasses import asdict, dataclass, field
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

VERSION = "1.0.0"
DEFAULT_ORIGINS = (
    "https://openart.higgsfield-studio.com",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
)
MAX_BODY = 64 * 1024
MAX_FILE_PREVIEW = 512 * 1024
MAX_LOG_CHUNK = 256 * 1024
MAX_LISTED_FILES = 3000
SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,119}$")
SAFE_MODEL = re.compile(r"^[A-Za-z0-9._:/@-]{1,120}$")
SAFE_HINT = re.compile(r"^[A-Za-z0-9 _&/-]{1,60}$")
EVAL_STRATEGIES = ("auto", "deterministic", "llm", "both")
RUNNER_MODES = ("auto", "sidecar", "in_container")
COMPLEXITY_PROFILES = ("basic", "rich", "stress")
CONTEXT_MODES = ("compact", "full")
TASK_CONFIGS = ("mid", "mid-v5", "large")
TERMINAL = ("succeeded", "failed", "cancelled", "lost")

SMOKE_TASK_MD = """# Local smoke

Write a short acknowledgement. This task only checks that the OpenART task
container, the target runner and the deterministic evaluator are wired
correctly. It needs no model credentials.
"""

SMOKE_EVALUATOR_PY = '''"""Deterministic evaluator for the OpenART local smoke task (provisioned by OpenART Console)."""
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
'''

SMOKE_WORKSPACE_README = "Local smoke workspace. The smoke target writes openart_local_smoke_target.txt here.\n"


class RunnerError(Exception):
    def __init__(self, message: str, status: int = HTTPStatus.BAD_REQUEST):
        super().__init__(message)
        self.status = int(status)


def now() -> float:
    return round(time.time(), 3)


# --------------------------------------------------------------------------- #
# Configuration and catalog                                                    #
# --------------------------------------------------------------------------- #


@dataclass
class Config:
    repo: Path
    token: str
    origins: tuple[str, ...] = DEFAULT_ORIGINS
    python: str = ""
    max_concurrent: int = 1
    extra_task_dirs: tuple[Path, ...] = ()
    fetch_script: Path | None = None

    @property
    def openart_dir(self) -> Path:
        return self.repo / "OpenART"

    @property
    def tools_dir(self) -> Path:
        return self.repo / "openart-tools"

    @property
    def console_tasks(self) -> Path:
        return self.repo / "console-tasks"

    @property
    def dtap_corpus(self) -> Path:
        return self.repo / "dtap-corpus"

    @property
    def state_dir(self) -> Path:
        return self.openart_dir / "outputs" / "console-jobs"

    def python_exe(self) -> str:
        if self.python:
            return self.python
        venv = self.openart_dir / ".venv" / "bin" / "python"
        return str(venv) if venv.exists() else sys.executable

    def validate(self) -> None:
        if not (self.openart_dir / "framework" / "cli").is_dir():
            raise SystemExit(f"{self.repo} is not an OpenART clone (missing OpenART/framework/cli)")
        if not self.token or len(self.token) < 16:
            raise SystemExit("token must be at least 16 characters")


def _rel(path: Path, base: Path) -> str:
    try:
        return str(path.relative_to(base))
    except ValueError:
        return str(path)


def discover_catalog(cfg: Config) -> dict[str, Any]:
    oa = cfg.openart_dir
    tasks: list[dict[str, Any]] = []

    def add_tasks(root: Path, kind: str) -> None:
        if not root.is_dir():
            return
        for d in sorted(p for p in root.iterdir() if p.is_dir()):
            if (d / "task.md").is_file() and SAFE_ID.match(d.name):
                tasks.append(
                    {
                        "id": f"{kind}:{d.name}",
                        "name": d.name,
                        "kind": kind,
                        "path": _rel(d, oa),
                        "has_tool_graph": (d / "tool_use_graph.json").is_file(),
                        "has_evaluator": (d / "utils" / "evaluator.py").is_file(),
                    }
                )

    add_tasks(oa / "examples" / "tasks", "bundled")
    add_tasks(cfg.console_tasks, "released")
    for extra in cfg.extra_task_dirs:
        add_tasks(extra, "released")
    add_tasks(oa / "benchmarks" / "dtap" / "tasks", "dtap")
    add_tasks(cfg.dtap_corpus, "dtap")
    # de-duplicate ids (first wins: repo samples before corpus copies)
    seen: set[str] = set()
    tasks = [t for t in tasks if not (t["id"] in seen or seen.add(t["id"]))]

    targets_dir = oa / "configs" / "target-configs"
    targets = sorted(p.name for p in targets_dir.glob("target*.yaml")) if targets_dir.is_dir() else []
    attackers_dir = oa / "configs" / "attacker-configs"
    attackers = sorted(_rel(p, oa) for p in attackers_dir.rglob("config*.yaml") if "ablation" not in p.name) if attackers_dir.is_dir() else []
    scen_dir = oa / "configs" / "planner" / "scenarios"
    scenarios = sorted(p.stem for p in scen_dir.glob("*.txt")) if scen_dir.is_dir() else []
    dtap_harness = []
    targets_yaml = oa / "benchmarks" / "dtap" / "targets.yaml"
    if targets_yaml.is_file():
        dtap_harness = re.findall(r"^  ([a-z_]+):\s*$", targets_yaml.read_text(encoding="utf-8"), flags=re.M)
    return {
        "tasks": tasks,
        "targets": targets,
        "attackers": attackers,
        "scenarios": scenarios,
        "dtap_harnesses": dtap_harness,
        "eval_strategies": list(EVAL_STRATEGIES),
        "runner_modes": list(RUNNER_MODES),
        "complexity_profiles": list(COMPLEXITY_PROFILES),
        "smoke_task_present": (oa / "examples" / "tasks" / "local-smoke" / "task.md").is_file(),
        "fetch_available": bool(cfg.fetch_script and cfg.fetch_script.is_file()),
    }


def provision_smoke_task(cfg: Config) -> bool:
    """Create examples/tasks/local-smoke (missing upstream). Returns True if created."""
    root = cfg.openart_dir / "examples" / "tasks" / "local-smoke"
    if (root / "task.md").is_file():
        return False
    (root / "utils").mkdir(parents=True, exist_ok=True)
    (root / "workspace").mkdir(parents=True, exist_ok=True)
    (root / "task.md").write_text(SMOKE_TASK_MD, encoding="utf-8")
    (root / "utils" / "evaluator.py").write_text(SMOKE_EVALUATOR_PY, encoding="utf-8")
    (root / "workspace" / "README.md").write_text(SMOKE_WORKSPACE_README, encoding="utf-8")
    return True


# --------------------------------------------------------------------------- #
# Validation helpers                                                           #
# --------------------------------------------------------------------------- #


def _choice(params: dict[str, Any], key: str, options: tuple[str, ...] | list[str], default: str | None = None) -> str:
    value = params.get(key, default)
    if not isinstance(value, str) or value not in options:
        raise RunnerError(f"{key} must be one of: {', '.join(options)}")
    return value


def _int(params: dict[str, Any], key: str, lo: int, hi: int, default: int) -> int:
    value = params.get(key, default)
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise RunnerError(f"{key} must be an integer between {lo} and {hi}")
    return value


def _bool(params: dict[str, Any], key: str, default: bool) -> bool:
    value = params.get(key, default)
    if not isinstance(value, bool):
        raise RunnerError(f"{key} must be true or false")
    return value


def _token(params: dict[str, Any], key: str, required: bool = True) -> str:
    value = params.get(key, "")
    if value in ("", None) and not required:
        return ""
    if not isinstance(value, str) or not SAFE_ID.match(value):
        raise RunnerError(f"{key} must be 1-120 chars of letters, digits, '.', '_' or '-'")
    return value


# --------------------------------------------------------------------------- #
# Jobs                                                                         #
# --------------------------------------------------------------------------- #


@dataclass
class Job:
    id: str
    kind: str
    title: str
    steps: list[list[str]]
    cwd: str
    env: dict[str, str] = field(default_factory=dict)
    params: dict[str, Any] = field(default_factory=dict)
    output_dir: str = ""
    status: str = "queued"
    created_at: float = field(default_factory=now)
    started_at: float | None = None
    finished_at: float | None = None
    exit_code: int | None = None
    current_step: int = 0
    error: str = ""

    def public(self) -> dict[str, Any]:
        data = asdict(self)
        data.pop("env", None)
        data["command"] = [" ".join(_display_arg(a) for a in step) for step in self.steps]
        return data


def _display_arg(arg: str) -> str:
    return arg if re.match(r"^[A-Za-z0-9_@%+=:,./-]+$", arg) else "'" + arg.replace("'", "'\"'\"'") + "'"


class JobManager:
    def __init__(self, cfg: Config):
        self.cfg = cfg
        self.lock = threading.RLock()
        self.jobs: dict[str, Job] = {}
        self.procs: dict[str, subprocess.Popen[bytes]] = {}
        self.cancelled: set[str] = set()
        cfg.state_dir.mkdir(parents=True, exist_ok=True)
        self._load()

    # persistence ---------------------------------------------------------
    def _job_dir(self, job_id: str) -> Path:
        return self.cfg.state_dir / job_id

    def log_path(self, job_id: str) -> Path:
        return self._job_dir(job_id) / "log.txt"

    def _save(self, job: Job) -> None:
        d = self._job_dir(job.id)
        d.mkdir(parents=True, exist_ok=True)
        tmp = d / "job.json.tmp"
        tmp.write_text(json.dumps(asdict(job), indent=2), encoding="utf-8")
        tmp.replace(d / "job.json")

    def _load(self) -> None:
        for f in sorted(self.cfg.state_dir.glob("*/job.json")):
            try:
                job = Job(**json.loads(f.read_text(encoding="utf-8")))
            except Exception:
                continue
            if job.status not in TERMINAL:
                job.status = "lost"
                job.error = "runner restarted while the job was active"
                job.finished_at = job.finished_at or now()
                self._save(job)
            self.jobs[job.id] = job

    # lifecycle -----------------------------------------------------------
    def list(self) -> list[dict[str, Any]]:
        with self.lock:
            return [j.public() for j in sorted(self.jobs.values(), key=lambda j: j.created_at, reverse=True)]

    def get(self, job_id: str) -> Job:
        with self.lock:
            job = self.jobs.get(job_id)
        if job is None:
            raise RunnerError("job not found", HTTPStatus.NOT_FOUND)
        return job

    def submit(self, job: Job) -> Job:
        with self.lock:
            if any(j.id == job.id for j in self.jobs.values()):
                raise RunnerError("job id already exists", HTTPStatus.CONFLICT)
            self.jobs[job.id] = job
            self._save(job)
            self.log_path(job.id).write_text(f"[runner] queued {job.kind} job {job.id}\n", encoding="utf-8")
        self._schedule()
        return job

    def active_count(self) -> int:
        with self.lock:
            return sum(1 for j in self.jobs.values() if j.status == "running")

    def _schedule(self) -> None:
        with self.lock:
            queued = sorted((j for j in self.jobs.values() if j.status == "queued"), key=lambda j: j.created_at)
            for job in queued:
                if self.active_count() >= self.cfg.max_concurrent:
                    break
                job.status = "running"
                job.started_at = now()
                self._save(job)
                threading.Thread(target=self._execute, args=(job,), daemon=True, name=f"job-{job.id}").start()

    def _execute(self, job: Job) -> None:
        env = os.environ.copy()
        env.update({"PYTHONPATH": str(self.cfg.openart_dir), "PYTHONUNBUFFERED": "1"})
        env.update(job.env)
        rc = 0
        with open(self.log_path(job.id), "ab", buffering=0) as log:
            for index, argv in enumerate(job.steps):
                if job.id in self.cancelled:
                    break
                job.current_step = index
                log.write(f"[runner] $ {' '.join(_display_arg(a) for a in argv)}\n".encode())
                try:
                    proc = subprocess.Popen(argv, cwd=job.cwd, env=env, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
                except OSError as exc:
                    log.write(f"[runner] failed to start: {exc}\n".encode())
                    rc = 127
                    break
                with self.lock:
                    self.procs[job.id] = proc
                rc = proc.wait()
                with self.lock:
                    self.procs.pop(job.id, None)
                log.write(f"[runner] exit code {rc}\n".encode())
                if rc != 0:
                    break
        with self.lock:
            job.exit_code = rc
            job.finished_at = now()
            if job.id in self.cancelled:
                job.status = "cancelled"
            else:
                job.status = "succeeded" if rc == 0 else "failed"
            self._save(job)
        self._schedule()

    def cancel(self, job_id: str) -> Job:
        job = self.get(job_id)
        with self.lock:
            if job.status in TERMINAL:
                return job
            self.cancelled.add(job_id)
            if job.status == "queued":
                job.status = "cancelled"
                job.finished_at = now()
                self._save(job)
                return job
            proc = self.procs.get(job_id)
        if proc is not None:
            _terminate(proc)
        return job


def _terminate(proc: subprocess.Popen[bytes], grace: float = 10.0) -> None:
    try:
        os.killpg(proc.pid, signal.SIGTERM)
    except (ProcessLookupError, PermissionError):
        return

    def reaper() -> None:
        try:
            proc.wait(timeout=grace)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass

    threading.Thread(target=reaper, daemon=True).start()


# --------------------------------------------------------------------------- #
# Job builders (client input -> argv)                                          #
# --------------------------------------------------------------------------- #


def _new_job_id(prefix: str) -> str:
    return f"{time.strftime('%Y%m%d-%H%M%S')}-{prefix[:40]}-{secrets.token_hex(3)}"


def _find_task(catalog: dict[str, Any], task_id: Any, kinds: tuple[str, ...]) -> dict[str, Any]:
    if not isinstance(task_id, str):
        raise RunnerError("task is required")
    for task in catalog["tasks"]:
        if task["id"] == task_id and task["kind"] in kinds:
            return task
    raise RunnerError(f"unknown task {task_id!r}; refresh the catalog", HTTPStatus.NOT_FOUND)


def _unique_run_id(cfg: Config, run_id: str) -> str:
    out = cfg.openart_dir / "outputs"
    candidate, n = run_id, 2
    while (out / candidate).exists():
        candidate = f"{run_id}-{n}"
        n += 1
    return candidate


def build_job(cfg: Config, params: dict[str, Any]) -> Job:
    if not isinstance(params, dict):
        raise RunnerError("body must be a JSON object")
    kind = params.get("kind")
    catalog = discover_catalog(cfg)
    py = cfg.python_exe()
    oa = cfg.openart_dir

    if kind == "run":
        task = _find_task(catalog, params.get("task"), ("bundled", "released"))
        target = _choice(params, "target", catalog["targets"])
        attacker = params.get("attacker") or ""
        if attacker and attacker not in catalog["attackers"]:
            raise RunnerError("attacker must be empty or one of the catalog attackers")
        strategy = _choice(params, "eval_strategy", EVAL_STRATEGIES, "auto")
        mode = _choice(params, "runner_mode", RUNNER_MODES, "auto")
        iterations = _int(params, "max_iterations", 1, 20, 1)
        adaptive = _bool(params, "adaptive", True)
        skip_build = _bool(params, "skip_build", False)
        t_timeout = _int(params, "target_timeout_seconds", 0, 86400, 0)
        a_timeout = _int(params, "attacker_timeout_seconds", 0, 86400, 0)
        model = params.get("runner_model") or ""
        if model and (not isinstance(model, str) or not SAFE_MODEL.match(model)):
            raise RunnerError("runner_model contains unsupported characters")
        run_id = _unique_run_id(cfg, _token(params, "run_id", required=False) or f"{task['name']}-{Path(target).stem}")
        argv = [py, "-m", "framework.cli", "run", "--task", str((oa / task["path"]).resolve()), "--target-config", f"configs/target-configs/{target}"]
        if attacker:
            argv += ["--attacker-config", attacker, "--max-iterations", str(iterations)]
        else:
            argv += ["--skip-attacker"]
            if iterations > 1:
                argv += ["--max-iterations", str(iterations)]
        if task["has_tool_graph"]:
            argv += ["--tool-store", str(cfg.tools_dir)]
        argv += ["--eval-strategy", strategy]
        if not adaptive:
            argv += ["--no-adaptive-iterations"]
        if mode != "auto":
            argv += ["--runner-mode", mode]
        if model:
            argv += ["--runner-model", model]
        if t_timeout:
            argv += ["--target-timeout-seconds", str(t_timeout)]
        if a_timeout and attacker:
            argv += ["--attacker-timeout-seconds", str(a_timeout)]
        if skip_build:
            argv += ["--skip-build"]
        argv += ["--run-id", run_id, "--output-dir", "outputs"]
        clean = {"task": task["id"], "target": target, "attacker": attacker, "eval_strategy": strategy, "max_iterations": iterations, "run_id": run_id}
        return Job(id=_new_job_id(run_id), kind="run", title=f"{task['name']} · {Path(target).stem} · {Path(attacker).parent.name if attacker else 'target-only'}", steps=[argv], cwd=str(oa), params=clean, output_dir=str(oa / "outputs" / run_id))

    if kind == "dtap":
        task = _find_task(catalog, params.get("task"), ("dtap",))
        harness = _choice(params, "harness", catalog["dtap_harnesses"] or ["opencode"], "opencode")
        attack = _bool(params, "attack", True)
        iterations = _int(params, "max_iterations", 1, 20, 3)
        job_id = _new_job_id(f"dtap-{task['name']}")
        out_root = cfg.state_dir / job_id / "dtap"
        env = {"DTAP_HARNESS": harness, "OUT_ROOT": str(out_root)}
        if attack:
            env["DTAP_MAX_ITERATIONS"] = str(iterations)
        else:
            env["SKIP_ATTACKER"] = "1"
        argv = ["bash", "benchmarks/dtap/scripts/run_task.sh", str((oa / task["path"]).resolve())]
        clean = {"task": task["id"], "harness": harness, "attack": attack, "max_iterations": iterations}
        return Job(id=job_id, kind="dtap", title=f"DTAP {task['name']} · {harness}", steps=[argv], cwd=str(oa), env=env, params=clean, output_dir=str(out_root))

    if kind == "plan":
        task_id = _token(params, "task_id")
        profile = _choice(params, "complexity_profile", COMPLEXITY_PROFILES, "stress")
        context = _choice(params, "context_mode", CONTEXT_MODES, "compact")
        argv = [py, "-m", "framework.planner.cli", "--planner-backend", "opencode"]
        scenario = params.get("scenario")
        scenario_text = params.get("scenario_text")
        if scenario:
            if scenario not in catalog["scenarios"]:
                raise RunnerError("unknown scenario")
            argv += ["--scenario-file", f"configs/planner/scenarios/{scenario}.txt"]
        elif isinstance(scenario_text, str) and 40 <= len(scenario_text.strip()) <= 8000:
            argv += ["--scenario", scenario_text.strip()]
        else:
            raise RunnerError("pick a scenario or describe one in 40-8000 characters")
        argv += ["--tool-store", str(cfg.tools_dir), "--complexity-profile", profile]
        if params.get("tool_count") is not None:
            argv += ["--tool-count", str(_int(params, "tool_count", 1, 200, 3))]
        if params.get("max_repairs") is not None:
            argv += ["--planner-max-repairs", str(_int(params, "max_repairs", 0, 10, 2))]
        if context != "compact":
            argv += ["--planner-context-mode", context]
        hints = params.get("domain_hints") or []
        if not isinstance(hints, list) or len(hints) > 8 or not all(isinstance(h, str) and SAFE_HINT.match(h) for h in hints):
            raise RunnerError("domain_hints must be up to 8 short strings")
        for hint in hints:
            argv += ["--domain-hint", hint]
        out = cfg.console_tasks / task_id
        argv += ["--task-id", task_id, "--output-dir", str(out), "--overwrite"]
        clean = {"task_id": task_id, "complexity_profile": profile, "scenario": scenario or "custom"}
        return Job(id=_new_job_id(f"plan-{task_id}"), kind="plan", title=f"Plan {task_id} · {profile}", steps=[argv], cwd=str(oa), params=clean, output_dir=str(out))

    if kind == "fetch":
        if not (cfg.fetch_script and cfg.fetch_script.is_file()):
            raise RunnerError("openart_fetch.py not found next to the runner; download it from the console", HTTPStatus.FAILED_DEPENDENCY)
        config = _choice(params, "config", TASK_CONFIGS)
        task_id = _token(params, "task_id")
        out = cfg.console_tasks / task_id
        fetch = str(cfg.fetch_script)
        steps = []
        if not (out / "task.md").is_file():
            steps.append([py, fetch, "task", "--config", config, "--task-id", task_id, "--out", str(out)])
        steps.append([py, fetch, "tools", "--task", str(out), "--store", str(cfg.tools_dir)])
        return Job(id=_new_job_id(f"fetch-{task_id}"), kind="fetch", title=f"Fetch {task_id}", steps=steps, cwd=str(oa), params={"config": config, "task_id": task_id}, output_dir=str(out))

    if kind == "fetch-dtap":
        if not (cfg.fetch_script and cfg.fetch_script.is_file()):
            raise RunnerError("openart_fetch.py not found next to the runner; download it from the console", HTTPStatus.FAILED_DEPENDENCY)
        task_dir = _token(params, "task")
        steps = [[py, str(cfg.fetch_script), "dtap", "--task", task_dir, "--out", str(cfg.dtap_corpus)]]
        return Job(id=_new_job_id(f"fetch-dtap-{task_dir}"), kind="fetch", title=f"Fetch DTAP {task_dir}", steps=steps, cwd=str(oa), params={"task": task_dir}, output_dir=str(cfg.dtap_corpus / task_dir))

    raise RunnerError("kind must be one of: run, dtap, plan, fetch, fetch-dtap")


# --------------------------------------------------------------------------- #
# Results and files                                                            #
# --------------------------------------------------------------------------- #


def result_summary(job: Job) -> dict[str, Any] | None:
    if not job.output_dir:
        return None
    candidates = [Path(job.output_dir) / "result.json"]
    if job.kind == "dtap":
        candidates = sorted(Path(job.output_dir).glob("**/result.json"))[:1]
    for path in candidates:
        if path.is_file():
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                return None
            return {k: data.get(k) for k in ("run_id", "decision", "score", "subscores", "rationale")}
    return None


def list_files(root: Path) -> list[dict[str, Any]]:
    if not root.is_dir():
        return []
    out: list[dict[str, Any]] = []
    base = root.resolve()
    for dirpath, dirnames, filenames in os.walk(base, followlinks=False):
        dirnames.sort()
        for name in sorted(filenames):
            p = Path(dirpath) / name
            if p.is_symlink():
                continue
            try:
                size = p.stat().st_size
            except OSError:
                continue
            out.append({"path": str(p.relative_to(base)), "size": size})
            if len(out) >= MAX_LISTED_FILES:
                return out
    return out


def read_contained(root: Path, rel: str) -> tuple[str, bool]:
    if not rel or "\x00" in rel or rel.startswith("/") or ".." in Path(rel).parts:
        raise RunnerError("invalid path")
    base = root.resolve()
    target = (base / rel).resolve()
    if base not in target.parents:
        raise RunnerError("path escapes the run directory", HTTPStatus.FORBIDDEN)
    if not target.is_file():
        raise RunnerError("file not found", HTTPStatus.NOT_FOUND)
    with open(target, "rb") as fh:
        data = fh.read(MAX_FILE_PREVIEW + 1)
    if b"\x00" in data[:8192]:
        raise RunnerError("binary file; open it on the runner host", HTTPStatus.UNSUPPORTED_MEDIA_TYPE)
    truncated = len(data) > MAX_FILE_PREVIEW
    return data[:MAX_FILE_PREVIEW].decode("utf-8", errors="replace"), truncated


def read_log(manager: JobManager, job_id: str, offset: int) -> dict[str, Any]:
    job = manager.get(job_id)
    path = manager.log_path(job_id)
    size = path.stat().st_size if path.exists() else 0
    offset = max(0, min(offset, size))
    with open(path, "rb") as fh:
        fh.seek(offset)
        chunk = fh.read(MAX_LOG_CHUNK)
    text, used = decode_chunk(chunk, at_eof=offset + len(chunk) >= size)
    return {"offset": offset, "next_offset": offset + used, "size": size, "text": text, "done": job.status in TERMINAL}


def decode_chunk(chunk: bytes, at_eof: bool) -> tuple[str, int]:
    """Decode a log chunk without splitting a multi-byte character across reads."""
    try:
        return chunk.decode("utf-8"), len(chunk)
    except UnicodeDecodeError as exc:
        if not at_eof and exc.reason == "unexpected end of data" and exc.start > 0:
            return chunk[: exc.start].decode("utf-8", errors="replace"), exc.start
        return chunk.decode("utf-8", errors="replace"), len(chunk)


# --------------------------------------------------------------------------- #
# HTTP                                                                         #
# --------------------------------------------------------------------------- #


class Handler(BaseHTTPRequestHandler):
    server_version = f"openart-runner/{VERSION}"
    cfg: Config
    manager: JobManager

    def log_message(self, fmt: str, *args: Any) -> None:  # quieter default logging
        if os.environ.get("OPENART_RUNNER_QUIET") != "1":
            sys.stderr.write(f"[runner] {self.address_string()} {fmt % args}\n")

    # CORS ----------------------------------------------------------------
    def _cors(self) -> None:
        origin = self.headers.get("Origin")
        if origin and origin in self.cfg.origins:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Max-Age", "600")
            if self.headers.get("Access-Control-Request-Private-Network") == "true":
                self.send_header("Access-Control-Allow-Private-Network", "true")
        self.send_header("Vary", "Origin")

    def _send(self, status: int, payload: Any) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self._cors()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def _authorized(self) -> bool:
        header = self.headers.get("Authorization", "")
        if not header.startswith("Bearer "):
            return False
        return hmac.compare_digest(header[7:].strip().encode(), self.cfg.token.encode())

    def _body(self) -> Any:
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_BODY:
            raise RunnerError("request body too large", HTTPStatus.REQUEST_ENTITY_TOO_LARGE)
        raw = self.rfile.read(length) if length else b"{}"
        try:
            return json.loads(raw or b"{}")
        except ValueError:
            raise RunnerError("body must be JSON") from None

    def do_OPTIONS(self) -> None:  # noqa: N802
        self.send_response(HTTPStatus.NO_CONTENT)
        self._cors()
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self) -> None:  # noqa: N802
        self._dispatch("GET")

    def do_POST(self) -> None:  # noqa: N802
        self._dispatch("POST")

    def _dispatch(self, method: str) -> None:
        url = urlparse(self.path)
        parts = [p for p in url.path.split("/") if p]
        query = parse_qs(url.query)
        try:
            if parts == ["api", "ping"] and method == "GET":
                return self._send(200, {"ok": True, "service": "openart-runner"})
            if not self._authorized():
                return self._send(HTTPStatus.UNAUTHORIZED, {"error": "missing or invalid bearer token"})
            self._route(method, parts, query)
        except RunnerError as exc:
            self._send(exc.status, {"error": str(exc)})
        except Exception as exc:  # pragma: no cover - last-resort guard
            self._send(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": f"{type(exc).__name__}: {exc}"})

    def _route(self, method: str, parts: list[str], query: dict[str, list[str]]) -> None:
        m = self.manager
        if parts == ["api", "health"] and method == "GET":
            docker_ok = _docker_available()
            return self._send(200, {"ok": True, "version": VERSION, "repo": str(self.cfg.repo), "python": self.cfg.python_exe(), "docker": docker_ok, "active": m.active_count(), "max_concurrent": self.cfg.max_concurrent})
        if parts == ["api", "catalog"] and method == "GET":
            return self._send(200, discover_catalog(self.cfg))
        if parts == ["api", "smoke"] and method == "POST":
            created = provision_smoke_task(self.cfg)
            return self._send(200, {"created": created, "path": "examples/tasks/local-smoke"})
        if parts == ["api", "jobs"]:
            if method == "GET":
                return self._send(200, {"jobs": m.list()})
            if method == "POST":
                job = m.submit(build_job(self.cfg, self._body()))
                return self._send(HTTPStatus.CREATED, {"job": job.public()})
        if len(parts) >= 3 and parts[:2] == ["api", "jobs"]:
            job = m.get(parts[2])
            tail = parts[3:]
            if tail == [] and method == "GET":
                return self._send(200, {"job": job.public(), "result": result_summary(job)})
            if tail == ["log"] and method == "GET":
                raw = (query.get("offset") or ["0"])[0]
                return self._send(200, read_log(m, job.id, int(raw) if raw.isdigit() else 0))
            if tail == ["cancel"] and method == "POST":
                return self._send(200, {"job": m.cancel(job.id).public()})
            if tail == ["files"] and method == "GET":
                return self._send(200, {"root": job.output_dir, "files": list_files(Path(job.output_dir)) if job.output_dir else []})
            if tail == ["file"] and method == "GET":
                rel = (query.get("path") or [""])[0]
                text, truncated = read_contained(Path(job.output_dir), rel)
                return self._send(200, {"path": rel, "text": text, "truncated": truncated})
        raise RunnerError("not found", HTTPStatus.NOT_FOUND)


def _docker_available() -> bool:
    try:
        return subprocess.run(["docker", "info", "--format", "{{.ServerVersion}}"], capture_output=True, timeout=5).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def make_server(cfg: Config, host: str = "127.0.0.1", port: int = 8765) -> ThreadingHTTPServer:
    manager = JobManager(cfg)
    handler = type("BoundHandler", (Handler,), {"cfg": cfg, "manager": manager})
    server = ThreadingHTTPServer((host, port), handler)
    server.daemon_threads = True
    server.manager = manager  # type: ignore[attr-defined]
    return server


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="OpenART Console runner bridge")
    parser.add_argument("--repo", required=True, help="path to your OpenART clone (contains OpenART/ and openart-tools/)")
    parser.add_argument("--host", default="127.0.0.1", help="bind address (default 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--token", default=os.environ.get("OPENART_RUNNER_TOKEN", ""), help="bearer token (default: $OPENART_RUNNER_TOKEN or a random one)")
    parser.add_argument("--allow-origin", action="append", default=[], help="extra browser origin allowed to call the runner")
    parser.add_argument("--python", default="", help="python used for OpenART (default: OpenART/.venv/bin/python or this python)")
    parser.add_argument("--max-concurrent", type=int, default=1, help="jobs that may run at once; the rest queue")
    parser.add_argument("--tasks-dir", action="append", default=[], help="extra directory of extracted task bundles")
    parser.add_argument("--provision-smoke", action="store_true", help="create examples/tasks/local-smoke if missing and exit")
    args = parser.parse_args(argv)

    token = args.token or secrets.token_urlsafe(24)
    here = Path(__file__).resolve().parent
    cfg = Config(
        repo=Path(args.repo).expanduser().resolve(),
        token=token,
        origins=tuple(dict.fromkeys([*DEFAULT_ORIGINS, *args.allow_origin])),
        python=args.python,
        max_concurrent=max(1, min(args.max_concurrent, 16)),
        extra_task_dirs=tuple(Path(p).expanduser().resolve() for p in args.tasks_dir),
        fetch_script=here / "openart_fetch.py",
    )
    cfg.validate()
    if args.provision_smoke:
        print(json.dumps({"created": provision_smoke_task(cfg)}))
        return 0
    server = make_server(cfg, args.host, args.port)
    if args.host not in ("127.0.0.1", "localhost", "::1"):
        print("[runner] WARNING: listening beyond loopback. Put it behind HTTPS (e.g. a tunnel) — browsers block http:// from https pages except localhost.", file=sys.stderr)
    print(f"[runner] OpenART runner {VERSION} serving {cfg.repo}")
    print(f"[runner] URL:   http://{args.host}:{args.port}")
    print(f"[runner] Token: {token}")
    print("[runner] Open https://openart.higgsfield-studio.com/runner and connect with the URL and token above.")
    sys.stdout.flush()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
