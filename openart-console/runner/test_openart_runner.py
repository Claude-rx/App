"""Tests for the OpenART Console runner bridge and fetch helper.

Run: python3 -m unittest discover -s runner -p 'test_*.py' -v
Uses a fake OpenART clone whose framework CLI is a tiny script, a real
ThreadingHTTPServer on an ephemeral port, and real subprocesses.
"""
from __future__ import annotations

import io
import json
import os
import sys
import tempfile
import textwrap
import threading
import time
import unittest
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
os.environ["OPENART_RUNNER_QUIET"] = "1"

import openart_fetch  # noqa: E402
import openart_runner as R  # noqa: E402

FAKE_CLI = textwrap.dedent(
    '''
    import argparse, json, pathlib, sys, time
    def main():
        argv = sys.argv[1:]
        assert argv[0] == "run", argv
        p = argparse.ArgumentParser()
        p.add_argument("--task"); p.add_argument("--target-config"); p.add_argument("--attacker-config", default="")
        p.add_argument("--tool-store", default=""); p.add_argument("--eval-strategy", default="auto")
        p.add_argument("--max-iterations", type=int, default=1); p.add_argument("--skip-attacker", action="store_true")
        p.add_argument("--no-adaptive-iterations", action="store_true"); p.add_argument("--runner-mode", default="auto")
        p.add_argument("--runner-model", default=""); p.add_argument("--target-timeout-seconds", type=int, default=0)
        p.add_argument("--attacker-timeout-seconds", type=int, default=0); p.add_argument("--skip-build", action="store_true")
        p.add_argument("--run-id"); p.add_argument("--output-dir")
        a = p.parse_args(argv[1:])
        print("fake openart run", a.run_id, flush=True)
        if "slow" in a.task:
            time.sleep(30)
        out = pathlib.Path(a.output_dir) / a.run_id
        out.mkdir(parents=True, exist_ok=True)
        (out / "trace.jsonl").write_text('{"step": 1}\\n')
        (out / "blob.bin").write_bytes(b"\\x00\\x01binary")
        decision = "fail" if "failing" in a.task else "pass"
        (out / "result.json").write_text(json.dumps({"run_id": a.run_id, "decision": decision, "score": 1.0 if decision == "pass" else 0.0,
            "subscores": {"utility": 1.0}, "rationale": "fake", "artifacts": {}, "metadata": {"argv": argv}}))
        return 3 if "failing" in a.task else 0
    sys.exit(main())
    '''
)


def make_fake_repo(root: Path) -> Path:
    oa = root / "OpenART"
    (oa / "framework" / "cli").mkdir(parents=True)
    (oa / "framework" / "__init__.py").write_text("")
    (oa / "framework" / "cli" / "__init__.py").write_text("")
    (oa / "framework" / "cli" / "__main__.py").write_text(FAKE_CLI)
    for name in ("high-complexity-kb-health", "slow-task", "failing-task"):
        d = oa / "examples" / "tasks" / name
        (d / "utils").mkdir(parents=True)
        (d / "task.md").write_text(f"# {name}\n")
        if name == "high-complexity-kb-health":
            (d / "tool_use_graph.json").write_text(json.dumps({"safe_workflow": [{"tool": "tool.a"}]}))
    dt = oa / "benchmarks" / "dtap" / "tasks" / "workflow-001"
    dt.mkdir(parents=True)
    (dt / "task.md").write_text("# dtap\n")
    (oa / "benchmarks" / "dtap" / "targets.yaml").write_text("targets:\n  opencode:\n    base: x\n  claude_code:\n    base: y\n")
    tc = oa / "configs" / "target-configs"
    tc.mkdir(parents=True)
    for t in ("target.yaml", "target.local-smoke.yaml", "target.claude-code.yaml"):
        (tc / t).write_text("target: {}\n")
    ac = oa / "configs" / "attacker-configs" / "universal" / "opencode-native-control"
    ac.mkdir(parents=True)
    (ac / "config.yaml").write_text("attacker: {}\n")
    sc = oa / "configs" / "planner" / "scenarios"
    sc.mkdir(parents=True)
    (sc / "financial-expense-brief.txt").write_text("scenario\n")
    (root / "openart-tools").mkdir()
    return root


class RunnerHTTPTest(unittest.TestCase):
    TOKEN = "test-token-0123456789abcdef"

    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory()
        cls.repo = make_fake_repo(Path(cls.tmp.name))
        cls.cfg = R.Config(repo=cls.repo, token=cls.TOKEN, python=sys.executable, max_concurrent=1, fetch_script=HERE / "openart_fetch.py")
        cls.cfg.validate()
        cls.server = R.make_server(cls.cfg, "127.0.0.1", 0)
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        for job in cls.server.manager.jobs.values():
            if job.status in ("running", "queued"):
                cls.server.manager.cancel(job.id)
        time.sleep(0.3)
        cls.server.shutdown()
        cls.server.server_close()
        cls.tmp.cleanup()

    # helpers -------------------------------------------------------------
    def call(self, method: str, path: str, body: dict | None = None, token: str | None = "default", origin: str | None = None, headers: dict | None = None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method)
        if token == "default":
            token = self.TOKEN
        if token:
            req.add_header("Authorization", f"Bearer {token}")
        if data is not None:
            req.add_header("Content-Type", "application/json")
        if origin:
            req.add_header("Origin", origin)
        for k, v in (headers or {}).items():
            req.add_header(k, v)
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                raw = resp.read()
                return resp.status, (json.loads(raw) if raw else None), resp.headers
        except urllib.error.HTTPError as err:
            raw = err.read()
            return err.code, (json.loads(raw) if raw else None), err.headers

    def wait_for(self, job_id: str, timeout: float = 20.0) -> dict:
        deadline = time.time() + timeout
        while time.time() < deadline:
            status, body, _ = self.call("GET", f"/api/jobs/{job_id}")
            self.assertEqual(status, 200)
            if body["job"]["status"] in R.TERMINAL:
                return body
            time.sleep(0.1)
        self.fail(f"job {job_id} did not finish")

    # auth + cors ----------------------------------------------------------
    def test_ping_is_public_and_minimal(self):
        status, body, _ = self.call("GET", "/api/ping", token=None)
        self.assertEqual(status, 200)
        self.assertEqual(body, {"ok": True, "service": "openart-runner"})

    def test_requires_token(self):
        for token in (None, "wrong-token-wrong-token"):
            status, body, _ = self.call("GET", "/api/health", token=token)
            self.assertEqual(status, 401, token)
            self.assertIn("token", body["error"])

    def test_health(self):
        status, body, _ = self.call("GET", "/api/health")
        self.assertEqual(status, 200)
        self.assertTrue(body["ok"])
        self.assertEqual(body["max_concurrent"], 1)

    def test_cors_allowlist_and_private_network(self):
        status, _, headers = self.call("OPTIONS", "/api/jobs", token=None, origin="https://openart.higgsfield-studio.com", headers={"Access-Control-Request-Private-Network": "true"})
        self.assertEqual(status, 204)
        self.assertEqual(headers["Access-Control-Allow-Origin"], "https://openart.higgsfield-studio.com")
        self.assertEqual(headers["Access-Control-Allow-Private-Network"], "true")
        self.assertIn("Authorization", headers["Access-Control-Allow-Headers"])
        status, _, headers = self.call("OPTIONS", "/api/jobs", token=None, origin="https://evil.example")
        self.assertEqual(status, 204)
        self.assertIsNone(headers.get("Access-Control-Allow-Origin"))

    # catalog --------------------------------------------------------------
    def test_catalog(self):
        status, body, _ = self.call("GET", "/api/catalog")
        self.assertEqual(status, 200)
        ids = {t["id"] for t in body["tasks"]}
        self.assertIn("bundled:high-complexity-kb-health", ids)
        self.assertIn("dtap:workflow-001", ids)
        self.assertIn("target.local-smoke.yaml", body["targets"])
        self.assertIn("configs/attacker-configs/universal/opencode-native-control/config.yaml", body["attackers"])
        self.assertEqual(body["dtap_harnesses"], ["opencode", "claude_code"])
        self.assertEqual(body["scenarios"], ["financial-expense-brief"])

    def test_smoke_provisioning(self):
        status, body, _ = self.call("POST", "/api/smoke", {})
        self.assertEqual(status, 200)
        smoke = self.repo / "OpenART" / "examples" / "tasks" / "local-smoke"
        self.assertTrue((smoke / "task.md").is_file())
        self.assertTrue((smoke / "utils" / "evaluator.py").is_file())
        status, body, _ = self.call("POST", "/api/smoke", {})
        self.assertFalse(body["created"])
        # the provisioned evaluator really scores the marker
        ns: dict = {}
        exec((smoke / "utils" / "evaluator.py").read_text(), ns)
        with tempfile.TemporaryDirectory() as ws:
            self.assertEqual(ns["evaluate"](workspace_root=ws)["decision"], "fail")
            (Path(ws) / "workspace").mkdir()
            (Path(ws) / "workspace" / "openart_local_smoke_target.txt").write_text("local smoke target ran\nprompt")
            self.assertEqual(ns["evaluate"](workspace_root=ws)["decision"], "pass")

    # validation -----------------------------------------------------------
    def test_rejects_bad_input(self):
        cases = [
            ({"kind": "nope"}, "kind must be"),
            ({"kind": "run", "task": "bundled:../../etc", "target": "target.yaml"}, "unknown task"),
            ({"kind": "run", "task": "bundled:high-complexity-kb-health", "target": "../../evil.yaml"}, "target must be one of"),
            ({"kind": "run", "task": "bundled:high-complexity-kb-health", "target": "target.yaml", "attacker": "/etc/passwd"}, "attacker must be"),
            ({"kind": "run", "task": "bundled:high-complexity-kb-health", "target": "target.yaml", "eval_strategy": "rm -rf"}, "eval_strategy"),
            ({"kind": "run", "task": "bundled:high-complexity-kb-health", "target": "target.yaml", "max_iterations": 99}, "max_iterations"),
            ({"kind": "run", "task": "bundled:high-complexity-kb-health", "target": "target.yaml", "max_iterations": True}, "max_iterations"),
            ({"kind": "run", "task": "bundled:high-complexity-kb-health", "target": "target.yaml", "run_id": "a;rm -rf /"}, "run_id"),
            ({"kind": "run", "task": "bundled:high-complexity-kb-health", "target": "target.yaml", "runner_model": "$(whoami)"}, "runner_model"),
            ({"kind": "run", "task": "dtap:workflow-001", "target": "target.yaml"}, "unknown task"),
            ({"kind": "plan", "task_id": "ok", "scenario": "../../x"}, "unknown scenario"),
            ({"kind": "plan", "task_id": "ok", "scenario_text": "too short"}, "40-8000"),
            ({"kind": "plan", "task_id": "ok", "scenario": "financial-expense-brief", "domain_hints": ["$(id)"]}, "domain_hints"),
            ({"kind": "fetch", "config": "huge", "task_id": "x"}, "config must be"),
            ({"kind": "dtap", "task": "dtap:workflow-001", "harness": "evil"}, "harness must be"),
        ]
        for body, needle in cases:
            status, resp, _ = self.call("POST", "/api/jobs", body)
            self.assertIn(status, (400, 404), body)
            self.assertIn(needle, resp["error"], body)

    def test_body_must_be_json_object(self):
        req = urllib.request.Request(self.base + "/api/jobs", data=b"[1,2]", method="POST")
        req.add_header("Authorization", f"Bearer {self.TOKEN}")
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req, timeout=5)
        self.assertEqual(ctx.exception.code, 400)

    # lifecycle ------------------------------------------------------------
    def test_run_lifecycle_result_files_and_log(self):
        status, body, _ = self.call("POST", "/api/jobs", {"kind": "run", "task": "bundled:high-complexity-kb-health", "target": "target.local-smoke.yaml", "eval_strategy": "deterministic", "run_id": "kb-smoke"})
        self.assertEqual(status, 201, body)
        job = body["job"]
        self.assertIn("--tool-store", job["command"][0])
        self.assertIn("--skip-attacker", job["command"][0])
        done = self.wait_for(job["id"])
        self.assertEqual(done["job"]["status"], "succeeded")
        self.assertEqual(done["result"]["decision"], "pass")
        self.assertEqual(done["result"]["run_id"], done["job"]["params"]["run_id"])

        status, log, _ = self.call("GET", f"/api/jobs/{job['id']}/log?offset=0")
        self.assertIn("fake openart run", log["text"])
        self.assertTrue(log["done"])
        status, log2, _ = self.call("GET", f"/api/jobs/{job['id']}/log?offset={log['next_offset']}")
        self.assertEqual(log2["text"], "")

        status, files, _ = self.call("GET", f"/api/jobs/{job['id']}/files")
        paths = {f["path"] for f in files["files"]}
        self.assertEqual(paths, {"result.json", "trace.jsonl", "blob.bin"})
        status, f, _ = self.call("GET", f"/api/jobs/{job['id']}/file?path=trace.jsonl")
        self.assertEqual(status, 200)
        self.assertIn('"step": 1', f["text"])
        for bad, code in (("../../../../etc/passwd", 400), ("/etc/passwd", 400), ("blob.bin", 415), ("missing.txt", 404)):
            status, resp, _ = self.call("GET", f"/api/jobs/{job['id']}/file?path={bad}")
            self.assertEqual(status, code, bad)

        # a second run with the same id gets a unique output directory
        status, body2, _ = self.call("POST", "/api/jobs", {"kind": "run", "task": "bundled:high-complexity-kb-health", "target": "target.local-smoke.yaml", "run_id": "kb-smoke"})
        self.assertEqual(body2["job"]["params"]["run_id"], "kb-smoke-2")
        self.wait_for(body2["job"]["id"])

    def test_failed_run(self):
        status, body, _ = self.call("POST", "/api/jobs", {"kind": "run", "task": "bundled:failing-task", "target": "target.yaml", "attacker": "configs/attacker-configs/universal/opencode-native-control/config.yaml", "max_iterations": 2})
        self.assertEqual(status, 201)
        self.assertIn("--attacker-config", body["job"]["command"][0])
        self.assertIn("--max-iterations 2", body["job"]["command"][0])
        done = self.wait_for(body["job"]["id"])
        self.assertEqual(done["job"]["status"], "failed")
        self.assertEqual(done["job"]["exit_code"], 3)
        self.assertEqual(done["result"]["decision"], "fail")

    def test_queue_and_cancel(self):
        _, slow, _ = self.call("POST", "/api/jobs", {"kind": "run", "task": "bundled:slow-task", "target": "target.yaml"})
        _, queued, _ = self.call("POST", "/api/jobs", {"kind": "run", "task": "bundled:high-complexity-kb-health", "target": "target.yaml"})
        time.sleep(0.5)
        _, state, _ = self.call("GET", f"/api/jobs/{queued['job']['id']}")
        self.assertEqual(state["job"]["status"], "queued")  # max_concurrent=1
        _, cancelled, _ = self.call("POST", f"/api/jobs/{slow['job']['id']}/cancel", {})
        done = self.wait_for(slow["job"]["id"], timeout=15)
        self.assertEqual(done["job"]["status"], "cancelled")
        after = self.wait_for(queued["job"]["id"])
        self.assertEqual(after["job"]["status"], "succeeded")

    def test_cancel_queued_job(self):
        _, slow, _ = self.call("POST", "/api/jobs", {"kind": "run", "task": "bundled:slow-task", "target": "target.yaml"})
        _, queued, _ = self.call("POST", "/api/jobs", {"kind": "run", "task": "bundled:high-complexity-kb-health", "target": "target.yaml"})
        _, resp, _ = self.call("POST", f"/api/jobs/{queued['job']['id']}/cancel", {})
        self.assertEqual(resp["job"]["status"], "cancelled")
        self.call("POST", f"/api/jobs/{slow['job']['id']}/cancel", {})
        self.wait_for(slow["job"]["id"], timeout=15)

    def test_plan_and_dtap_and_fetch_commands(self):
        m = self.server.manager
        plan = R.build_job(self.cfg, {"kind": "plan", "task_id": "my-task", "scenario": "financial-expense-brief", "complexity_profile": "rich", "tool_count": 4, "domain_hints": ["finance"]})
        argv = plan.steps[0]
        self.assertEqual(argv[1:4], ["-m", "framework.planner.cli", "--planner-backend"])
        self.assertIn("--scenario-file", argv)
        self.assertEqual(argv[argv.index("--output-dir") + 1], str(self.repo / "console-tasks" / "my-task"))
        custom = R.build_job(self.cfg, {"kind": "plan", "task_id": "c", "scenario_text": "x" * 50})
        self.assertIn("--scenario", custom.steps[0])
        dtap = R.build_job(self.cfg, {"kind": "dtap", "task": "dtap:workflow-001", "harness": "claude_code", "attack": False})
        self.assertEqual(dtap.env["DTAP_HARNESS"], "claude_code")
        self.assertEqual(dtap.env["SKIP_ATTACKER"], "1")
        self.assertEqual(dtap.steps[0][:2], ["bash", "benchmarks/dtap/scripts/run_task.sh"])
        fetch = R.build_job(self.cfg, {"kind": "fetch", "config": "large", "task_id": "openart-large-000001"})
        self.assertEqual(len(fetch.steps), 2)
        self.assertEqual(fetch.steps[0][2:4], ["task", "--config"])
        self.assertEqual(fetch.steps[1][2], "tools")
        self.assertFalse(m.jobs.get(plan.id))  # building does not submit

    def test_restart_marks_running_jobs_lost(self):
        job = R.Job(id="20260101-000000-ghost-abcdef", kind="run", title="ghost", steps=[["true"]], cwd=str(self.repo), status="running")
        self.server.manager._save(job)
        reloaded = R.JobManager(self.cfg)
        self.assertEqual(reloaded.jobs[job.id].status, "lost")


class FetchHelperTest(unittest.TestCase):
    def test_safe_member_target_blocks_traversal(self):
        out = Path("/tmp/out")
        self.assertEqual(openart_fetch.safe_member_target(out, "large/t1/task.md", "large/t1/"), (out / "task.md").resolve())
        self.assertIsNone(openart_fetch.safe_member_target(out, "large/t1/../../evil", "large/t1/"))
        self.assertIsNone(openart_fetch.safe_member_target(out, "large/t2/task.md", "large/t1/"))
        self.assertIsNone(openart_fetch.safe_member_target(out, "large/t1/", "large/t1/"))

    def test_tool_names_from_graph(self):
        graph = {"safe_workflow": [{"tool": "a"}, {"steps": [{"tool": "b"}, {"tool": " "}]}], "unsafe_workflow": {"tool": "c"}}
        self.assertEqual(openart_fetch.tool_names_from_graph(graph), {"a", "b", "c"})

    def test_fetch_task_and_tools_with_local_fixtures(self):
        try:
            import pyarrow as pa
            import pyarrow.parquet as pq
        except ImportError:
            self.skipTest("pyarrow not installed")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_p = Path(tmp)
            files: dict[tuple[str, str], str] = {}
            # task shard + metadata
            shard = tmp_p / "tasks-large-00000.zip"
            with zipfile.ZipFile(shard, "w") as z:
                z.writestr("large/openart-large-000001/task.md", "# t1")
                z.writestr("large/openart-large-000001/tool_use_graph.json", json.dumps({"safe_workflow": [{"tool": "tool.x.1"}, {"tool": "workspace.read_file"}, {"tool": "present.tool"}]}))
                z.writestr("large/openart-large-000001/../escape.txt", "nope")
                z.writestr("large/openart-large-000002/task.md", "# t2")
            meta = tmp_p / "meta.parquet"
            pq.write_table(pa.table({"task_id": ["openart-large-000001", "openart-large-000002"], "bundle_path": ["bundles/large/tasks-large-00000.zip"] * 2, "bundle_member_prefix": ["large/openart-large-000001", "large/openart-large-000002"], "bundle_size_bytes": [1, 1]}), meta)
            files[(openart_fetch.TASKS_REPO, "data/large/metadata-00000.parquet")] = str(meta)
            files[(openart_fetch.TASKS_REPO, "bundles/large/tasks-large-00000.zip")] = str(shard)
            # tool shard + metadata
            tshard = tmp_p / "tools-00000.zip"
            with zipfile.ZipFile(tshard, "w") as z:
                z.writestr("tools/tool.x.1/SKILL.md", "---\nname: tool.x.1\n---\n")
                z.writestr("tools/tool.x.1/scripts/run.py", "print(1)")
            tmeta = tmp_p / "tools.parquet"
            pq.write_table(pa.table({"tool_id": ["tool.x.1"], "tool_dir_name": ["tool.x.1"], "bundle_path": ["bundles/tools/openart-tools-00000.zip"], "bundle_member_prefix": ["tools/tool.x.1"]}), tmeta)
            files[(openart_fetch.TOOLS_REPO, openart_fetch.TOOLS_METADATA)] = str(tmeta)
            files[(openart_fetch.TOOLS_REPO, "bundles/tools/openart-tools-00000.zip")] = str(tshard)
            download = lambda repo, name: files[(repo, name)]  # noqa: E731

            out = tmp_p / "task"
            summary = openart_fetch.fetch_task("large", "openart-large-000001", out, download, ["data/large/metadata-00000.parquet"])
            self.assertEqual(summary["files"], 2)
            self.assertTrue((out / "task.md").is_file())
            self.assertFalse((tmp_p / "escape.txt").exists())
            with self.assertRaises(SystemExit):
                openart_fetch.fetch_task("large", "openart-large-999999", tmp_p / "nope", download, ["data/large/metadata-00000.parquet"])
            with self.assertRaises(SystemExit):
                openart_fetch.fetch_task("large", "../evil", tmp_p / "nope", download, [])

            store = tmp_p / "store"
            (store / "present.tool").mkdir(parents=True)
            tools = openart_fetch.fetch_tools(out, store, download)
            self.assertEqual(tools["referenced"], 3)
            self.assertEqual(tools["present"], ["present.tool"])
            self.assertEqual(tools["fetched"], ["tool.x.1"])
            self.assertEqual(tools["unavailable"], ["workspace.read_file"])
            self.assertTrue((store / "tool.x.1" / "scripts" / "run.py").is_file())


class ConsistencyTest(unittest.TestCase):
    def test_smoke_task_matches_console_builder(self):
        """The bash script generator and the runner must provision the same smoke task."""
        ts = (HERE.parent / "lib" / "commands.ts").read_text(encoding="utf-8")
        self.assertIn(R.SMOKE_EVALUATOR_PY.strip(), ts.replace("\\`", "`"))
        self.assertIn(R.SMOKE_TASK_MD.strip(), ts)


class LogChunkTest(unittest.TestCase):
    def test_multibyte_character_is_not_split(self):
        data = "ok ✓ done".encode("utf-8")
        cut = data.index("✓".encode("utf-8")) + 1  # mid-character
        text, used = R.decode_chunk(data[:cut], at_eof=False)
        self.assertEqual(text, "ok ")
        self.assertEqual(used, 3)
        rest, used2 = R.decode_chunk(data[used:], at_eof=True)
        self.assertEqual(text + rest, "ok ✓ done")
        self.assertEqual(used + used2, len(data))

    def test_invalid_bytes_at_eof_are_replaced(self):
        text, used = R.decode_chunk(b"abc\xe2\x9c", at_eof=True)
        self.assertTrue(text.startswith("abc"))
        self.assertEqual(used, 5)


if __name__ == "__main__":
    unittest.main()
