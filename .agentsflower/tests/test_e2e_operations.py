"""Missing-link operational evidence: public retry, migration and recovery entries joined end to end.

The fixtures are disposable and all workers are simulated. Fault injection writes only the initial
crash state; the operations under test are the public run_task.py, tick.py and install.py entries.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS))
import test_endcheck  # noqa: E402
import test_scenarios  # noqa: E402

FLOW = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(FLOW / "tools"))
import run_task  # noqa: E402


def clean_env(tmp, extra=None):
    env = {k: v for k, v in os.environ.items() if not k.startswith("AGENTFLOW_")}
    env.update(PYTHONUTF8="1", AGENTFLOW_MACHINE_STATE_DIR=str(Path(tmp) / "machine"))
    env.update(extra or {})
    return env


class ControlledStopRetryTest(test_scenarios.ScenarioFixture):
    """The missing retry join: --stop is the controlled failure, then a normal relaunch continues."""

    def test_controlled_stop_then_normal_retry_preserves_draft_and_attempt_history(self):
        self.make_task(
            "stop-retry", "Finish a draft after a controlled stop",
            "a worker is stopped mid-draft; a normal retry must continue the preserved artifact.",
            allowed="- `src/draft.py` - the draft\n",
            criteria="- [ ] P-01: the stopped draft is finished by the retry\n",
            checks="- `python -c \"print(1)\"` - placeholder check\n",
            files={"src/draft.py": "# baseline draft\n"})
        self.fake_devin(
            'Path("src/draft.py").write_text("# partial retry draft\\n", encoding="utf-8")\n'
            'import time\ntime.sleep(120)\n')
        r = self.launch("T-001", "devin")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        deadline = time.monotonic() + 20
        draft = self.wt / "src" / "draft.py"
        while time.monotonic() < deadline:
            if draft.exists() and "partial retry draft" in draft.read_text(encoding="utf-8"):
                break
            time.sleep(0.2)
        self.assertIn("partial retry draft", draft.read_text(encoding="utf-8"),
                      "the controlled worker did not write its draft before the stop")
        running = self.attempt()
        self.assertEqual(running["status"], "running")
        lease = running.get("machineLease")
        self.assertTrue(lease, "the running attempt must expose its machine lease")
        registry = Path(self.env["AGENTFLOW_MACHINE_STATE_DIR"]) / "registry.json"
        leases = json.loads(registry.read_text(encoding="utf-8"))["leases"]
        self.assertTrue(any(item["token"] == lease for item in leases),
                        "the lease is not visible while the controlled worker runs")

        r = self.launch("T-001", "--stop")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        first = self.attempt()
        self.assertEqual((first["status"], first["stopReason"]), ("error", "stopped"))
        self.assertIn("src/draft.py", first["recovery"]["repos"][0]["modified"])
        self.assertEqual(draft.read_text(encoding="utf-8"), "# partial retry draft\n",
                         "--stop must preserve the unfinished artifact")
        leases = json.loads(registry.read_text(encoding="utf-8"))["leases"]
        self.assertFalse(any(item["token"] == lease for item in leases),
                         "the controlled stop did not release the machine lease")

        result = test_scenarios.write_result(
            "- src/draft.py - finished by the retry after the controlled stop\n",
            "- P-01: pass - evidence: src/draft.py\n")
        self.fake_devin(
            'text = Path("src/draft.py").read_text(encoding="utf-8")\n'
            'assert "partial retry draft" in text, "the retry lost the preserved draft"\n'
            'Path("src/draft.py").write_text(text + "# finished by the normal retry\\n", encoding="utf-8")\n'
            'git("add", "src/draft.py")\n'
            'git("commit", "-qm", "finish the stopped draft")\n'
            'open(TASK, "a", encoding="utf-8").write(' + repr(result) + '.format(sha=sha()))\n')
        r = self.launch("T-001", "devin")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        second = self.wait_done()
        self.assertEqual((second["status"], second["stopReason"]), ("exited", "completed"))
        history = json.loads(self.rt_file.read_text(encoding="utf-8-sig"))["attempts"]
        self.assertEqual([a["n"] for a in history], [1, 2])
        self.assertEqual((history[0]["status"], history[0]["stopReason"]), ("error", "stopped"))
        self.assertIn("'stopped'", second["handover"])
        self.assertIn("1 modified", second["handover"])
        self.assertEqual(draft.read_text(encoding="utf-8"),
                         "# partial retry draft\n# finished by the normal retry\n")
        log = subprocess.run(["git", "-C", str(self.wt), "log", "-1", "--format=%s"],
                             capture_output=True, text=True, check=True).stdout.strip()
        self.assertEqual(log, "finish the stopped draft")


class PublicMigrationOperationsTest(unittest.TestCase):
    """The missing migration join: install.py itself is the CLI, not an in-process helper call."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name) / "project"
        self.env = clean_env(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, text):
        p = self.repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        return p

    def task_text(self, tid, title, tool, depends, branch):
        return (f"# {tid}: {title}\n\nRole: developer\nTool: {tool}\nStage: 3\nDepends on: {depends}\n"
                f"Branch: {branch}\nWorktree: {Path(self.tmp.name) / 'wt' / branch}\n"
                "Independent check: tester\nResume: none\n\n## Goal\n\ncontinue the open work\n\n"
                "## Allowed files\n\n- `src/x.py`\n\n## Acceptance criteria\n\n- [ ] P-01: finished\n\n"
                "## Checks\n\n- `python -c \"print(1)\"`\n\n## Result\n")

    def seed_legacy_project(self):
        old = self.repo / ".agentflow"
        self.write(".agentflow/VERSION", test_scenarios.OLD_VERSION + "\n")
        self.write(".agentflow/docs/ai-handoff-protocol.md", "# old protocol\n")
        self.write(".agentflow/docs/project-rules.md", "# Project rules\n\n- Main branch: master.\n")
        self.write(".agentflow/docs/project-plan.md", "# Roadmap\n\n## Stage 3: operations\n\nState: current\n")
        self.write(".agentflow/docs/model-options.json", '{"options": {"devin": {"tool": "devin"}}}\n')
        self.write(".agentflow/state/handoff.md", "# Handoff\n\nopen operations\n")
        self.write(".agentflow/state/decisions.md", "# Decisions\n\n- keep the open tasks\n")
        self.write(".agentflow/state/tasks.md",
                   "# Task Ledger\n\nWritten only through `python .agentflow/tools/ledger.py`.\n\n"
                   "| ID | Title | Stage | Role | Tool | Status | Depends on | Commit / artifact | Notes | Updated |\n"
                   "|---|---|---|---|---|---|---|---|---|---|\n"
                   "| T-007 | open bug fix | 3 | developer | devin | in progress |  |  | attempt 1 failed | 2026-10-20 09:00 |\n"
                   "| T-009 | open docs task | 3 | developer | codex | ready | T-007 |  |  | 2026-10-20 09:30 |\n")
        self.write(".agentflow/tasks/T-007-open-bugfix.md",
                   self.task_text("T-007", "open bug fix", "devin", "none", "t-007-open-bugfix"))
        self.write(".agentflow/tasks/T-009-open-docs.md",
                   self.task_text("T-009", "open docs task", "codex", "T-007", "t-009-open-docs"))
        runtime = {"taskId": "T-007", "attempts": [{
            "n": 1, "taskId": "T-007", "tool": "devin", "manual": False, "status": "error",
            "exitCode": 2, "limitHit": False, "stopReason": "implementation",
            "startedAt": "2026-10-20T09:00:00Z", "finishedAt": "2026-10-20T09:10:00Z"}]}
        self.write(".agentflow/tasks/.runtime/T-007.json", json.dumps(runtime, indent=2) + "\n")
        self.write("runbook/deploy.md", "# project-owned runbook\n")
        test_endcheck.git(self.repo.parent, "init", "-q", "-b", "master", str(self.repo))
        test_endcheck.git(self.repo, "config", "user.name", "t")
        test_endcheck.git(self.repo, "config", "user.email", "t@example.invalid")
        test_endcheck.git(self.repo, "add", "-A")
        test_endcheck.git(self.repo, "commit", "-qm", "legacy project with open tasks")
        return old

    def test_install_cli_update_preserves_open_tasks_memory_and_runtime_operability(self):
        old = self.seed_legacy_project()
        preserved = {p.relative_to(old).as_posix(): p.read_bytes()
                     for p in old.rglob("*") if p.is_file()}
        r = subprocess.run([sys.executable, str(FLOW / "tools" / "install.py"), str(self.repo), "--update"],
                           cwd=self.repo, env=self.env, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("migrate:", r.stdout)
        new = self.repo / ".agentsflower"
        self.assertFalse(old.exists())
        self.assertTrue((new / "docs/ai-handoff-protocol.md").exists())
        for rel in ("state/tasks.md", "state/handoff.md", "state/decisions.md",
                    "docs/project-rules.md", "docs/project-plan.md", "docs/model-options.json",
                    "tasks/T-007-open-bugfix.md", "tasks/T-009-open-docs.md",
                    "tasks/.runtime/T-007.json"):
            self.assertEqual((new / rel).read_bytes(), preserved[rel],
                             f"project-owned {rel} did not survive the public installer migration")
        self.assertEqual((self.repo / "runbook/deploy.md").read_text(encoding="utf-8"),
                         "# project-owned runbook\n")

        def tool(name, *args):
            return subprocess.run([sys.executable, str(new / "tools" / name), *args],
                                  cwd=self.repo, env=self.env, capture_output=True, text=True,
                                  encoding="utf-8", errors="replace")

        show7 = tool("ledger.py", "show", "T-007")
        self.assertEqual(show7.returncode, 0, show7.stdout + show7.stderr)
        self.assertIn("in progress", show7.stdout)
        show9 = tool("ledger.py", "show", "T-009")
        self.assertEqual(show9.returncode, 0, show9.stdout + show9.stderr)
        self.assertIn("ready", show9.stdout)
        out = Path(self.tmp.name) / "migrated-task.json"
        parsed = tool("gate.py", "task", "T-007", "--out", str(out))
        self.assertEqual(parsed.returncode, 0, parsed.stdout + parsed.stderr)
        contract = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual((contract["role"], contract["branch"]), ("developer", "t-007-open-bugfix"))
        self.assertEqual(contract["criteria"], ["P-01"])
        status = tool("run_task.py", "--status")
        self.assertEqual(status.returncode, 0, status.stdout + status.stderr)
        line = next((x for x in status.stdout.splitlines() if x.startswith("T-007")), "")
        self.assertTrue(line, status.stdout)
        self.assertEqual(line.split()[1], "error")
        self.assertIn("stop=implementation", line)


class DeadAndUncertainRecoveryTest(test_scenarios.ScenarioFixture):
    """The missing recovery join: tick.py, --status, the ledger and machine leases observe one state."""

    def machine(self, *args):
        return subprocess.run([sys.executable, str(self.flow / "tools" / "machine_capacity.py"), *args],
                              cwd=self.root, env=self.env, capture_output=True, text=True,
                              encoding="utf-8", errors="replace")

    def claim_lease(self, tid, pid, start):
        args = ["claim", "devin", str(self.root), tid, "--pid", str(pid)]
        if start is not None:
            args += ["--pid-start", str(start)]
        r = self.machine(*args)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        token = r.stdout.strip()
        self.assertRegex(token, r"^[0-9a-f]{32}$")
        return token

    def activate_lease(self, token, pid, start):
        args = ["activate", token, str(pid)]
        if start is not None:
            args += ["--pid-start", str(start)]
        r = self.machine(*args)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def seed_running_attempt(self, tid, pid, start, lease):
        started = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        rt = {"taskId": tid, "attempts": [{
            "n": 1, "taskId": tid, "tool": "devin", "manual": False, "status": "running",
            "pid": pid, "pidStart": start, "machineLease": lease, "startedAt": started,
            "finishedAt": None, "exitCode": None, "limitHit": False, "stopReason": None, "log": None}]}
        path = self.flow / "tasks" / ".runtime" / f"{tid}.json"
        path.write_text(json.dumps(rt, indent=2), encoding="utf-8")

    def test_dead_and_uncertain_states_are_consistent_across_public_observers(self):
        self.make_task(
            "recovery", "Observe recovery state consistently",
            "a dead worker and an identity-uncertain worker must not be reported as the same state.",
            allowed="- `src/x.txt` - fixture product\n",
            criteria="- [ ] P-01: fixture\n",
            checks="- `python -c \"print(1)\"` - placeholder check\n",
            files={"src/x.txt": "x\n"})
        source = self.task_file().read_text(encoding="utf-8")
        (self.flow / "tasks" / "T-002-recovery.md").write_text(
            source.replace("T-001", "T-002").replace("t-001-recovery", "t-002-recovery"), encoding="utf-8")
        self.tool("ledger.py", "add", "T-002", "--title", "Observe uncertain recovery", "--stage", "5",
                  "--role", "developer", "--tool", "devin", "--status", "ready")

        gone = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
        gone_start = run_task.pid_start(gone.pid)
        gone.kill()
        gone.wait()
        live = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])

        def cleanup_live():
            if live.poll() is None:
                live.kill()
            live.wait()
        self.addCleanup(cleanup_live)
        live_start = run_task.pid_start(live.pid)
        uncertain_start = live_start + 10_000_000 if live_start is not None else None
        dead_lease = self.claim_lease("T-001", gone.pid, gone_start)
        uncertain_lease = self.claim_lease("T-002", live.pid, live_start)
        self.activate_lease(uncertain_lease, live.pid, live_start)
        self.activate_lease(dead_lease, gone.pid, gone_start)  # no registry read may clean it before the tick
        self.seed_running_attempt("T-001", gone.pid, gone_start, dead_lease)
        self.seed_running_attempt("T-002", live.pid, uncertain_start, uncertain_lease)
        self.tool("ledger.py", "set", "T-001", "--status", "in progress")
        self.tool("ledger.py", "set", "T-002", "--status", "in progress")
        registry = Path(self.env["AGENTFLOW_MACHINE_STATE_DIR"]) / "registry.json"
        leases = json.loads(registry.read_text(encoding="utf-8"))["leases"]
        self.assertTrue(any(item["token"] == dead_lease for item in leases))
        self.assertTrue(any(item["token"] == uncertain_lease for item in leases))

        tick_env = {**self.env, "AGENTFLOW_ORCHESTRATORS": ""}  # no unrelated capacity janitor masks lease release
        r = subprocess.run([sys.executable, str(self.flow / "tools" / "tick.py"), "run", "--json"],
                           cwd=self.root, env=tick_env, capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        report = json.loads(r.stdout)
        self.assertTrue(any(x.get("task") == "T-001" and x.get("action") == "reconcile"
                            for x in report["acted"]), report)
        self.assertTrue(any(x.get("task") == "T-001" and "Outcome missing" in x.get("detail", "")
                            for x in report["needs"]), report)
        self.assertTrue(any(x.get("task") == "T-002" and "unconfirmed" in x.get("detail", "")
                            for x in report["needs"]), report)
        written = json.loads((self.flow / "tasks" / ".runtime" / "tick.json").read_text(encoding="utf-8"))
        self.assertEqual(written["needs"], report["needs"])

        rt1 = json.loads((self.flow / "tasks" / ".runtime" / "T-001.json").read_text(encoding="utf-8-sig"))
        rt2 = json.loads((self.flow / "tasks" / ".runtime" / "T-002.json").read_text(encoding="utf-8-sig"))
        self.assertEqual((rt1["attempts"][0]["status"], rt1["attempts"][0]["stopReason"]), ("error", "dead"))
        self.assertIn("recovery", rt1["attempts"][0])
        self.assertEqual(rt2["attempts"][0]["status"], "running",
                         "an identity-uncertain process must stay locked, not be reconciled away")
        for tid in ("T-001", "T-002"):
            show = self.tool("ledger.py", "show", tid)
            self.assertIn("in progress", show.stdout)
        leases = json.loads(registry.read_text(encoding="utf-8"))["leases"]
        self.assertFalse(any(item["token"] == dead_lease for item in leases),
                         "a confirmed-dead worker still occupies a machine lease")
        self.assertTrue(any(item["token"] == uncertain_lease and item["pid"] == live.pid
                            for item in leases),
                        "the identity-uncertain worker's lease must stay visible while it is locked")

        status = self.launch("--status")
        self.assertEqual(status.returncode, 0, status.stdout + status.stderr)
        lines = {line.split()[0]: line for line in status.stdout.splitlines() if re.match(r"^T-\d+\s", line)}
        self.assertEqual(lines["T-001"].split()[1], "error")
        self.assertIn("stop=dead", lines["T-001"])
        self.assertEqual(lines["T-002"].split()[1], "blocked")


if __name__ == "__main__":
    unittest.main()
