"""Public lifecycle evidence join for Studio task inception through launch admission.

The downstream worker -> verify -> accept lifecycle is already covered by test_scenarios.py.
These tests add only the missing public-entry segment: Studio HTTP inception produces a Task
File, the public route.py CLI assesses that exact contract through a clearly simulated local
TypeSafe boundary, and the public run_task.py launcher enforces the persisted requirements-hash
binding before a worker starts. The worker CLI is a fake local executable: no real provider,
model, account, TypeSafe service or network result is claimed here.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest.mock import patch

FLOW = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(FLOW / "tools"))
import studio  # noqa: E402

SIMULATED_TYPESAFE_KEY = "simulated-typesafe-key-not-a-secret"
SIMULATED_TYPESAFE_REQUEST_ID = "req_simulated_typesafe_boundary"


def choice_answer(choice, confidence, probabilities):
    return {"type": "choice", "choice": choice, "confidence": confidence, "probabilities": probabilities}


def score_answer(score, confidence=0.9):
    return {"type": "score", "score": score, "confidence": confidence,
            "probabilities": {"0": 0.1, "1": 0.3, "2": 0.6},
            "legend": {"0": "Small", "1": "Moderate", "2": "Hard"}}


class SimulatedTypeSafeHandler(BaseHTTPRequestHandler):
    """A local TypeSafe API stand-in: the real HTTP shape, explicitly not the live service."""

    answers = {}
    seen = []

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        type(self).seen.append({
            "auth": self.headers.get("Authorization"),
            "body": body,
            "path": self.path,
        })
        data = json.dumps({
            "model": "jev-1.13.0",
            "answers": type(self).answers,
            "usage": {"input_tokens": 120, "output_tokens": 12},
        }).encode("utf-8")
        self.send_response(200)
        self.send_header("x-typesafe-request-id", SIMULATED_TYPESAFE_REQUEST_ID)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


MODEL_OPTIONS = {
    "policy": "disposable lifecycle fixture: choose the adequate devin floor option",
    "jev_model": "jev-1.13.0",
    "floor": {"option": "devin-high", "effort": "high"},
    "prefer": ["devin"],
    "recommended": {"high": ["devin-high"]},
    "options": {
        "devin": {
            "tool": "devin",
            "model": "swe-2-high",
            "tier": "high",
            "what": "CLI default descriptor for admission identity resolution",
        },
        "devin-high": {
            "tool": "devin",
            "model": "swe-2-high",
            "efforts": ["medium", "high"],
            "what": "disposable public lifecycle fixture",
        },
    },
}


class PublicLifecycleFixture(unittest.TestCase):
    """A disposable project plus real local HTTP servers for Studio and simulated TypeSafe."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._cleanup_tmp)
        base = Path(self.tmp.name)
        self.root = base / "p"
        self.flow = self.root / ".agentsflower"
        self.machine = base / "machine"
        shutil.copytree(FLOW / "tools", self.flow / "tools", ignore=shutil.ignore_patterns("__pycache__"))
        (self.flow / "tasks").mkdir(parents=True)
        (self.flow / "state").mkdir()
        (self.flow / "docs").mkdir()
        (self.flow / "roles").mkdir()
        shutil.copy(FLOW / "tasks" / "_template.md", self.flow / "tasks" / "_template.md")
        (self.flow / "docs" / "model-options.json").write_text(json.dumps(MODEL_OPTIONS), encoding="utf-8")
        (self.flow / "docs" / "ai-handoff-protocol.md").write_text("# disposable fixture protocol\n", encoding="utf-8")
        (self.flow / "roles" / "developer.md").write_text("# disposable fixture developer role\n", encoding="utf-8")
        (self.root / "src").mkdir()
        (self.root / "src" / "e2e_probe.py").write_text("VALUE = 1\n", encoding="utf-8")
        (self.root / ".gitignore").write_text("__pycache__/\n.agentsflower/tasks/.runtime/\n", encoding="utf-8")
        self.git(base, "init", "-q", "-b", "main", str(self.root))
        self.git(self.root, "config", "user.name", "lifecycle-fixture")
        self.git(self.root, "config", "user.email", "lifecycle@example.invalid")
        self.git(self.root, "add", "-A")
        self.git(self.root, "commit", "-qm", "disposable fixture base")

        self.attached_file = base / "attached_projects.json"
        attached_patch = patch.object(studio, "ATTACHED_FILE", self.attached_file)
        attached_patch.start()
        self.addCleanup(attached_patch.stop)
        studio.save_attached_project(str(self.root))

        self.studio_server = HTTPServer(("127.0.0.1", 0), studio.StudioHandler)
        self.studio_thread = threading.Thread(target=self.studio_server.serve_forever, daemon=True)
        self.studio_thread.start()
        self.addCleanup(self._stop_studio)

        SimulatedTypeSafeHandler.seen = []
        SimulatedTypeSafeHandler.answers = {
            "option": choice_answer("devin-high", 0.96, {"devin-high": 1.0}),
            "effort": choice_answer("high", 0.95, {"high": 0.95, "medium": 0.05}),
            "complexity": score_answer(0.4),
        }
        self.typesafe_server = HTTPServer(("127.0.0.1", 0), SimulatedTypeSafeHandler)
        self.typesafe_thread = threading.Thread(target=self.typesafe_server.serve_forever, daemon=True)
        self.typesafe_thread.start()
        self.addCleanup(self._stop_typesafe)

        self.created_worktrees = []

    @staticmethod
    def git(cwd, *args):
        subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True)

    def _cleanup_tmp(self):
        for wt in getattr(self, "created_worktrees", []):
            if Path(wt).exists():
                subprocess.run(["git", "-C", str(self.root), "worktree", "remove", "--force", str(wt)],
                               capture_output=True)
            if Path(wt).exists():
                shutil.rmtree(wt, ignore_errors=True)
        subprocess.run(["git", "-C", str(self.root), "worktree", "prune"], capture_output=True)
        for _ in range(10):
            try:
                self.tmp.cleanup()
                return
            except OSError:
                time.sleep(0.2)
        self.tmp.cleanup()

    def _stop_studio(self):
        self.studio_server.shutdown()
        self.studio_server.server_close()
        self.studio_thread.join(timeout=5)

    def _stop_typesafe(self):
        self.typesafe_server.shutdown()
        self.typesafe_server.server_close()
        self.typesafe_thread.join(timeout=5)

    def api(self, path, method="GET", body=None):
        url = f"http://127.0.0.1:{self.studio_server.server_address[1]}{path}"
        data = json.dumps(body).encode("utf-8") if body is not None else None
        req = urllib.request.Request(url, data=data, method=method,
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            try:
                return e.code, json.loads(e.read().decode("utf-8"))
            except Exception:
                return e.code, {}

    def clean_env(self):
        env = {k: v for k, v in os.environ.items()
               if not k.startswith(("AGENTFLOW_", "TYPESAFE_", "ACP_"))}
        env.update({
            "PYTHONUTF8": "1",
            "AGENTFLOW_MACHINE_STATE_DIR": str(self.machine),
            "AGENTFLOW_ROUTE_ASSUME_CLI_AVAILABLE": "1",
            "AGENTFLOW_WORKER_TIMEOUT": "0",
            "AGENTFLOW_TASK_TIMEOUT": "0",
        })
        env["PATH"] = str(Path(sys.executable).parent) + os.pathsep + env.get("PATH", "")
        return env

    def tool(self, name, *args, env=None, check=True, timeout=30):
        run_env = self.clean_env() if env is None else env
        r = subprocess.run([sys.executable, "-X", "utf8", str(self.flow / "tools" / name), *args],
                           cwd=self.root, env=run_env, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=timeout)
        if check:
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r

    def gate_task(self, tid):
        r = self.tool("gate.py", "task", tid)
        return json.loads(r.stdout)

    def ledger_show_row(self, tid):
        r = self.tool("ledger.py", "show", tid)
        lines = [line for line in r.stdout.splitlines() if line.strip()]
        self.assertEqual(len(lines), 1, r.stdout)
        cells = [c.strip() for c in lines[0].strip().strip("|").split("|")]
        cols = ["ID", "Title", "Stage", "Role", "Tool", "Status", "Depends on",
                "Commit / artifact", "Notes", "Updated"]
        self.assertEqual(len(cells), len(cols), cells)
        row = dict(zip(cols, cells))
        self.assertEqual(row["ID"], tid, row)
        return row

    def fake_devin(self):
        """Create a fake devin executable whose probes and worker invocation are explicitly simulated."""
        if os.name == "nt":
            exe = Path(self.tmp.name) / "fake-devin.cmd"
            exe.write_text(
                "@echo off\r\n"
                "if \"%~1\"==\"--version\" (echo fake-devin 9.9.9 simulated& exit /b 0)\r\n"
                "if \"%~1\"==\"auth\" (echo ok& exit /b 0)\r\n"
                "if \"%~2\"==\"reply with the single word ok\" if \"%~3\"==\"--respect-workspace-trust\" (echo ok& exit /b 0)\r\n"
                "echo fake-devin worker simulated\r\n"
                "exit /b 0\r\n",
                encoding="ascii")
        else:
            exe = Path(self.tmp.name) / "fake-devin.sh"
            exe.write_text(
                "#!/bin/sh\n"
                "if [ \"$1\" = \"--version\" ]; then echo 'fake-devin 9.9.9 simulated'; exit 0; fi\n"
                "if [ \"$1\" = \"auth\" ]; then echo ok; exit 0; fi\n"
                "if [ \"$2\" = \"reply with the single word ok\" ] && [ \"$3\" = \"--respect-workspace-trust\" ]; then echo ok; exit 0; fi\n"
                "echo 'fake-devin worker simulated'\n"
                "exit 0\n",
                encoding="ascii")
            exe.chmod(0o755)
        return exe

    def run_task(self, tid):
        env = self.clean_env()
        env["AGENTFLOW_DEVIN"] = str(self.fake_devin())
        env["AGENTFLOW_DEVIN_MODEL_PROBE"] = "on"
        env["AGENTFLOW_PYTHON"] = sys.executable
        env["AGENTFLOW_WORKER_PYTHON"] = sys.executable
        return self.tool("run_task.py", tid, "devin", env=env, check=False, timeout=30)

    def route_cli(self, tid):
        env = self.clean_env()
        env["TYPESAFE_BASE_URL"] = f"http://127.0.0.1:{self.typesafe_server.server_address[1]}"
        env["TYPESAFE_API_KEY"] = SIMULATED_TYPESAFE_KEY
        return self.tool("route.py", tid, "--apply", env=env, check=False, timeout=30)

    def inception_task(self):
        """Drive the UI-facing public HTTP path; no Task File is written by the test itself."""
        before = set((self.flow / "tasks").glob("T-*.md"))
        code, synth = self.api("/api/task/synthesize", method="POST", body={
            "project": str(self.root),
            "thread": "research",
            "effort": "high",
            "messages": [{
                "role": "user",
                "content": "1. Make a minor lifecycle probe edit in src/e2e_probe.py.",
            }],
        })
        self.assertEqual(code, 200, synth)
        self.assertTrue(synth.get("ok"), synth)
        candidates = [t for t in synth.get("tasks", []) if str(t.get("depends") or "none") == "none"]
        self.assertTrue(candidates, synth)
        draft = candidates[0]
        self.assertEqual(draft.get("assessment"), "draft", draft)

        code, reg = self.api("/api/task/pool/register", method="POST", body={
            "project": str(self.root),
            "tasks": [draft],
        })
        self.assertEqual(code, 200, reg)
        self.assertTrue(reg.get("ok"), reg)
        created = set((self.flow / "tasks").glob("T-*.md")) - before
        self.assertEqual(len(created), 1, f"expected exactly one Studio-created Task File: {created}")
        task_file = next(iter(created))
        return draft["id"], task_file, reg

    def route_history(self, tid):
        path = self.flow / "tasks" / ".runtime" / f"{tid}.route.json"
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []

    def runtime_state(self, tid):
        path = self.flow / "tasks" / ".runtime" / f"{tid}.json"
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"attempts": []}

    def wait_attempt_finished(self, tid, timeout=20):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            attempts = self.runtime_state(tid).get("attempts", [])
            if attempts and attempts[-1].get("status") != "running":
                return attempts[-1]
            time.sleep(0.2)
        self.fail(f"attempt did not finish: {self.runtime_state(tid)}")

    def remember_worktree(self, parsed):
        for checkout in parsed.get("checkouts") or []:
            path = checkout.get("path")
            if path and path not in self.created_worktrees:
                self.created_worktrees.append(path)


class StudioInceptionTests(PublicLifecycleFixture):
    def test_studio_http_inception_writes_parseable_task_file(self):
        tid, task_file, reg = self.inception_task()
        text = task_file.read_text(encoding="utf-8")
        self.assertIn("Assessment: draft", text)
        self.assertIn(task_file.relative_to(self.root).as_posix(), reg.get("files", []))

        parsed = self.gate_task(tid)
        self.remember_worktree(parsed)
        self.assertEqual(parsed["id"], tid)
        self.assertEqual(parsed["role"], "developer")
        self.assertTrue(parsed["branch"].startswith(tid.lower() + "-"))
        self.assertTrue(parsed["worktree"], parsed)
        self.assertRegex(parsed["requirementsHash"], r"^[0-9a-f]{64}$")
        self.assertIn("C-01", parsed["criteria"])
        self.assertTrue(parsed["checks"], "gate must parse executable public Checks from the generated contract")
        ledger_row = self.ledger_show_row(tid)
        self.assertEqual(ledger_row["Status"], "ready")


class RouteAdmissionJoinTests(PublicLifecycleFixture):
    def test_simulated_typesafe_route_cli_and_public_launch_admission_join_generated_contract(self):
        """TypeSafe and devin here are local simulations; the public CLIs and evidence join are real."""
        tid, task_file, _reg = self.inception_task()
        parsed = self.gate_task(tid)
        self.remember_worktree(parsed)
        requirements_hash = parsed["requirementsHash"]
        rt_file = self.flow / "tasks" / ".runtime" / f"{tid}.json"

        missing = self.run_task(tid)
        self.assertEqual(missing.returncode, 1, missing.stdout + missing.stderr)
        missing_text = missing.stdout + missing.stderr
        self.assertIn("routing admission refused", missing_text)
        self.assertIn("no recorded routing assessment", missing_text)
        self.assertFalse(rt_file.exists(), "a refused launch must create no attempt")
        self.assertEqual(self.route_history(tid), [])

        routed = self.route_cli(tid)
        self.assertEqual(routed.returncode, 0, routed.stdout + routed.stderr)
        self.assertIn("TypeSafe jev-1.13.0", routed.stdout)
        self.assertEqual(len(SimulatedTypeSafeHandler.seen), 1,
                         "the route CLI must reach the local simulated boundary exactly once")
        self.assertEqual(SimulatedTypeSafeHandler.seen[0]["auth"], f"Bearer {SIMULATED_TYPESAFE_KEY}")
        self.assertIn("questions", SimulatedTypeSafeHandler.seen[0]["body"])

        history = self.route_history(tid)
        self.assertTrue(history, "route.py must persist an assessment")
        assessment = history[-1]
        self.assertEqual(assessment["event"], "assessment")
        self.assertEqual(assessment["status"], "ok")
        self.assertEqual(assessment["source"], "jev")
        self.assertEqual(assessment["requestId"], SIMULATED_TYPESAFE_REQUEST_ID)
        self.assertEqual(assessment["requirementsHash"], requirements_hash)
        self.assertEqual(assessment["selected"]["tool"], "devin")
        self.assertEqual(assessment["selected"]["model"], "swe-2-high")
        self.assertEqual(assessment["selected"]["effort"], "high")
        self.assertEqual(self.gate_task(tid)["requirementsHash"], requirements_hash,
                         "--apply may rewrite routing fields but must not change the contract binding")

        original_text = task_file.read_text(encoding="utf-8")
        try:
            task_file.write_text(original_text.replace("## Goal", "## Goal\n\nHash mutation probe.", 1),
                                 encoding="utf-8")
            stale = self.run_task(tid)
            self.assertEqual(stale.returncode, 1, stale.stdout + stale.stderr)
            stale_text = stale.stdout + stale.stderr
            self.assertIn("routing admission refused", stale_text)
            self.assertIn("requirementsHash differs", stale_text)
            self.assertFalse(rt_file.exists(), "a stale-assessment refusal must create no attempt")
        finally:
            task_file.write_text(original_text, encoding="utf-8")
        self.assertEqual(self.gate_task(tid)["requirementsHash"], requirements_hash)

        admitted = self.run_task(tid)
        self.assertEqual(admitted.returncode, 0, admitted.stdout + admitted.stderr)
        self.assertIn(f"{tid} attempt 1 started", admitted.stdout + admitted.stderr)
        history = self.route_history(tid)
        admissions = [e for e in history if e.get("event") == "admission"]
        self.assertEqual(len(admissions), 1, history)
        admission = admissions[0]
        self.assertEqual(admission["source"], "jev")
        self.assertEqual(admission["requirementsHash"], requirements_hash)
        self.assertEqual(admission["jevRequestId"], SIMULATED_TYPESAFE_REQUEST_ID)
        self.assertEqual(admission["admitted"]["tool"], "devin")
        self.assertEqual(admission["admitted"]["model"], "swe-2-high")
        self.assertEqual(admission["admitted"]["effort"], "high")
        self.assertEqual(admission["admitted"]["tier"], "high")
        self.assertFalse(admission["deviation"], admission)

        attempt = self.wait_attempt_finished(tid)
        self.assertEqual(attempt["status"], "exited", attempt)
        self.assertEqual(attempt["stopReason"], "completed", attempt)
        self.assertIn("fake-devin", attempt["resourceCheck"]["exe"])
        self.assertEqual(attempt["resourceCheck"]["modelProbe"]["result"], "ok")


if __name__ == "__main__":
    unittest.main()
