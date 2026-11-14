"""install.py on throwaway repositories: existing project files survive, nothing is deleted, refusals hold."""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

FLOW = Path(__file__).resolve().parents[1]
TEMPLATE = FLOW.parent
sys.path.insert(0, str(FLOW / "tools"))
import install  # noqa: E402

OWN_AGENTS = "# Workspace rules\n\nOne task, one branch.\n"
OWN_IGNORE = "/graft/\n"
REAL_LEDGER_ROW = "| T-001 | real task | 1 | developer | devin | done | - | - | - | 2026-11-01 |\n"
REAL_DECISIONS = "# Decisions\n\nUse the merge-protected layout.\n"
REAL_LOG = "# Session log\n\n" + "real work happened\n" * 40
REAL_RULES = "# Project rules\n\n- Main branch: master.\n"
REAL_TASK = "# T-001: real task\n\nRole: developer\n"


def sh(cwd, *cmd):
    return subprocess.run(cmd, cwd=cwd, check=True, capture_output=True, text=True)


class InstallTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.machine_env = patch.dict(os.environ, {
            "AGENTFLOW_MACHINE_STATE_DIR": self.tmp.name,
            "GIT_CEILING_DIRECTORIES": str(Path(self.tmp.name).resolve()),
        })
        self.machine_env.start()
        self.addCleanup(self.machine_env.stop)
        self.repo = self.make_repo("project")

    def make_repo(self, name):
        repo = Path(self.tmp.name) / name
        repo.mkdir()
        sh(repo, "git", "init", "-q", "-b", "master")
        sh(repo, "git", "config", "user.email", "t@example.invalid")
        sh(repo, "git", "config", "user.name", "t")
        # a project that already has its own instructions, tasks/ and tools/ (like a real workspace)
        (repo / "AGENTS.md").write_text(OWN_AGENTS, encoding="utf-8")
        (repo / ".gitignore").write_text(OWN_IGNORE, encoding="utf-8")
        (repo / "tasks").mkdir()
        (repo / "tasks" / "plan.md").write_text("own task notes\n", encoding="utf-8")
        (repo / "tools").mkdir()
        (repo / "tools" / "verify.ps1").write_text("# own script\n", encoding="utf-8")
        sh(repo, "git", "add", "-A")
        sh(repo, "git", "commit", "-qm", "init")
        return repo

    def tearDown(self):
        self.tmp.cleanup()

    def run_install(self, update=False, dry=False, repo=None):
        with contextlib.redirect_stdout(io.StringIO()):
            return install.install(repo or self.repo, update, dry)

    def tree_snapshot(self, repo):
        """Relative path -> content map of everything outside .git/ (dirs as
        '<path>/' entries), so two runs' final trees can be compared exactly.
        template-source.json's timestamp is normalized."""
        snap = {}
        for p in sorted(repo.rglob("*")):
            rel = p.relative_to(repo)
            if ".git" in rel.parts:
                continue
            if p.is_dir():
                snap[rel.as_posix() + "/"] = None
            elif rel.name == "template-source.json":
                data = json.loads(p.read_text(encoding="utf-8"))
                data.pop("at", None)
                snap[rel.as_posix()] = data
            else:
                snap[rel.as_posix()] = p.read_bytes()
        return snap

    def rename_failing_on(self, src, dst):
        """A Path.rename replacement that raises on one matching call - the pinned
        interruption-injection mechanism for migration retry tests."""
        real_rename = Path.rename

        def flaky_rename(path, target, *args, **kwargs):
            if path == src and Path(target) == dst:
                raise OSError(5, "simulated interruption")
            return real_rename(path, target, *args, **kwargs)

        return flaky_rename

    def rmdir_failing_on(self, target):
        """A Path.rmdir replacement that raises on one matching call - the pinned
        interruption-injection mechanism for migration retry tests."""
        real_rmdir = Path.rmdir

        def flaky_rmdir(path, *args, **kwargs):
            if path == target:
                raise OSError(5, "simulated interruption")
            return real_rmdir(path, *args, **kwargs)

        return flaky_rmdir

    def test_install_keeps_project_files_and_adds_blocks(self):
        plan = self.run_install()
        self.assertTrue(plan.actions)
        agents = (self.repo / "AGENTS.md").read_text(encoding="utf-8")
        self.assertTrue(agents.startswith(OWN_AGENTS.rstrip("\n")), "own rules must stay first and unchanged")
        self.assertIn(install.BEGIN, agents)
        self.assertIn(f"AgentsFlower version: {install.version()}", agents)
        self.assertTrue((self.repo / ".gitignore").read_text(encoding="utf-8").startswith("/graft/"))
        self.assertEqual((self.repo / "tasks" / "plan.md").read_text(encoding="utf-8"), "own task notes\n")
        self.assertEqual((self.repo / "tools" / "verify.ps1").read_text(encoding="utf-8"), "# own script\n")
        for rel in ("docs/ai-handoff-protocol.md", "tools/gate.py", "tools/run-task.ps1", "VERSION",
                    "state/handoff.md", "docs/project-rules.md"):
            self.assertTrue((self.repo / ".agentsflower" / rel).exists(), rel)
        ledger = (self.repo / ".agentsflower" / "state" / "tasks.md").read_text(encoding="utf-8")
        self.assertIn("| ID | Title | Stage | Role | Tool | Status |", ledger,
                      "install creates the task ledger stub with the standard table header")
        self.assertFalse(any(p.name == "__pycache__" for p in (self.repo / ".agentsflower").rglob("*")))
        self.assertEqual((self.repo / ".claude" / "commands" / "start-role.md").read_text(encoding="utf-8"),
                         install.command_pointer("start-role"))

    def test_dry_run_writes_nothing(self):
        before = sorted(p.relative_to(self.repo).as_posix() for p in self.repo.rglob("*") if ".git" not in p.parts)
        plan = self.run_install(dry=True)
        after = sorted(p.relative_to(self.repo).as_posix() for p in self.repo.rglob("*") if ".git" not in p.parts)
        self.assertTrue(plan.actions)
        self.assertEqual(before, after)

    def test_second_install_refused_and_update_is_idempotent(self):
        self.run_install()
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-qm", "agentsflower")
        with self.assertRaises(SystemExit):
            self.run_install()
        self.assertEqual(self.run_install(update=True).actions, [])

    def test_install_delivers_dashboard_assets_and_builds_every_page(self):
        """T-048: the roadmap assets are installed, the repository-only mockups are
        not, and the installed build.py produces the full page set offline on a fresh
        install (0 tasks) - including when the ledger file is absent, as in projects
        installed before the tasks.md stub existed (T-183)."""
        self.run_install()
        flow = self.repo / ".agentsflower"
        for rel in ("dashboard/roadmap_template.html", "dashboard/roadmap.css", "dashboard/roadmap.js"):
            self.assertTrue((flow / rel).is_file(), rel)
        self.assertFalse((flow / "dashboard" / "mockups").exists(),
                         "mockups stay in the template repository; they are not installed")
        env = {k: v for k, v in os.environ.items() if not k.startswith("AGENTSFLOWER_") and not k.startswith("AGENTFLOW_")}
        env["PYTHONUTF8"] = "1"
        show = subprocess.run([sys.executable, str(flow / "tools" / "ledger.py"), "show"],
                              cwd=self.repo, env=env, capture_output=True, text=True)
        self.assertEqual(show.returncode, 0, show.stdout + show.stderr)
        build = subprocess.run([sys.executable, str(flow / "dashboard" / "build.py")],
                               cwd=self.repo, env=env, capture_output=True, text=True)
        self.assertEqual(build.returncode, 0, build.stdout + build.stderr)
        for page in ("index.html", "graph.html", "roadmap.html"):
            self.assertTrue((flow / "dashboard" / "out" / page).is_file(), page)
        roadmap = (flow / "dashboard" / "out" / "roadmap.html").read_text(encoding="utf-8")
        self.assertIn('"schemaVersion": 1', roadmap)
        self.assertIn('"id": "1"', roadmap)  # the stub plan's stage parsed without migration

        (flow / "state" / "tasks.md").unlink()
        build = subprocess.run([sys.executable, str(flow / "dashboard" / "build.py")],
                               cwd=self.repo, env=env, capture_output=True, text=True)
        self.assertEqual(build.returncode, 0, build.stdout + build.stderr)
        self.assertFalse((flow / "state" / "tasks.md").exists(),
                         "the read-only dashboard build does not recreate the ledger")

    def test_update_refuses_uncommitted_template_file_and_keeps_project_additions(self):
        self.run_install()
        (self.repo / ".agentsflower" / "tools" / "launch.ps1").write_text("# machine wrapper\n", encoding="utf-8")
        (self.repo / ".agentsflower" / "state" / "decisions.md").write_text("# Decisions\n\nmine\n", encoding="utf-8")
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-qm", "agentsflower")
        gate = self.repo / ".agentsflower" / "tools" / "gate.py"
        gate.write_text(gate.read_text(encoding="utf-8") + "\n# local edit\n", encoding="utf-8")
        with self.assertRaises(SystemExit) as stop:
            self.run_install(update=True)
        self.assertIn(".agentsflower/tools/gate.py", str(stop.exception))
        sh(self.repo, "git", "checkout", "--", ".agentsflower/tools/gate.py")
        plan = self.run_install(update=True)
        self.assertTrue(any("launch.ps1" in n for n in plan.notes))
        self.assertTrue((self.repo / ".agentsflower" / "tools" / "launch.ps1").exists())
        self.assertIn("mine", (self.repo / ".agentsflower" / "state" / "decisions.md").read_text(encoding="utf-8"))

    def test_block_is_replaced_not_duplicated(self):
        self.run_install()
        p = self.repo / "AGENTS.md"
        p.write_text(p.read_text(encoding="utf-8").replace("AgentsFlower version:", "AgentsFlower version: OLD"), encoding="utf-8")
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-qm", "agentsflower")
        self.run_install(update=True)
        text = p.read_text(encoding="utf-8")
        self.assertEqual(text.count(install.BEGIN), 1)
        self.assertNotIn("OLD", text)
        self.assertTrue(text.startswith(OWN_AGENTS.rstrip("\n")))
        self.assertEqual(text.count(install.BEGIN), 1)
        self.assertNotIn("OLD", text)
        self.assertTrue(text.startswith(OWN_AGENTS.rstrip("\n")))

    def test_foreign_command_file_is_kept(self):
        own = self.repo / ".claude" / "commands" / "start-session.md"
        own.parent.mkdir(parents=True)
        own.write_text("my own command\n", encoding="utf-8")
        plan = self.run_install()
        self.assertEqual(own.read_text(encoding="utf-8"), "my own command\n")
        self.assertTrue(any("start-session.md" in n for n in plan.notes))

    def plan_mcp(self, client="claude", dry=False):
        plan = install.Plan(dry)
        install.plan_mcp_config(plan, self.repo, client)
        return plan

    def test_mcp_flag_is_opt_in_and_writes_config(self):
        self.run_install(dry=True)  # baseline without the flag
        self.assertFalse((self.repo / ".mcp.json").exists())
        install.install(self.repo, False, True, mcp=True)
        self.assertFalse((self.repo / ".mcp.json").exists(), "dry-run writes nothing")
        install.install(self.repo, False, False, mcp=True)
        data = json.loads((self.repo / ".mcp.json").read_text(encoding="utf-8"))
        entry = data["mcpServers"]["agentsflower"]
        self.assertEqual(entry["args"],
                         [str(self.repo.resolve() / ".agentsflower" / "tools" / "mcp_server.py")])
        self.assertNotIn("env", entry, "no credentials are persisted")
        self.assertNotIn("--enable-orchestrator-tools", entry["args"], "privileged tools stay off")

    def test_mcp_merge_preserves_foreign_config_and_is_idempotent(self):
        cfg = self.repo / ".mcp.json"
        foreign = {"note": "keep me", "mcpServers": {"other": {"command": "othertool", "args": ["--x"]}}}
        cfg.write_text(json.dumps(foreign), encoding="utf-8")
        self.plan_mcp()
        data = json.loads(cfg.read_text(encoding="utf-8"))
        self.assertEqual(data["note"], "keep me")
        self.assertEqual(data["mcpServers"]["other"], foreign["mcpServers"]["other"])
        self.assertIn("agentsflower", data["mcpServers"])
        self.assertEqual(self.plan_mcp().actions, [], "merging the same entry is a no-op")

    def test_mcp_refuses_malformed_json_and_conflicting_entry(self):
        cfg = self.repo / ".mcp.json"
        cfg.write_text("{not json", encoding="utf-8")
        with self.assertRaises(SystemExit):
            self.plan_mcp()
        self.assertEqual(cfg.read_text(encoding="utf-8"), "{not json")
        cfg.write_text(json.dumps({"mcpServers": {"agentsflower": {"command": "other", "args": []}}}),
                       encoding="utf-8")
        with self.assertRaises(SystemExit) as stop:
            self.plan_mcp()
        self.assertIn("agentsflower", str(stop.exception))
        self.assertEqual(json.loads(cfg.read_text(encoding="utf-8"))["mcpServers"]["agentsflower"]["command"],
                         "other", "the unmanaged entry is left untouched")
        cfg.write_text(json.dumps(["not", "an", "object"]), encoding="utf-8")
        with self.assertRaises(SystemExit):
            self.plan_mcp()

    def test_mcp_refusal_preflight_leaves_target_untouched(self):
        """T-239 M-01/M-02: with --mcp the client config is validated before any
        write - a malformed file or a foreign agentsflower/agentflow entry refuses
        before git init, file writes or project registration."""
        cases = (
            ("{not json", "not valid JSON"),
            (json.dumps({"mcpServers": {"agentsflower": {"command": "other", "args": []}}}),
             "agentsflower"),
            (json.dumps({"mcpServers": {"agentflow": {"command": "other", "args": []}}}),
             "agentflow"),
        )
        for i, (text, fragment) in enumerate(cases):
            with self.subTest(i=i):
                plain = Path(self.tmp.name) / f"mcp{i}"
                plain.mkdir()
                (plain / "app.py").write_text("print('hi')\n", encoding="utf-8")
                cfg = plain / ".mcp.json"
                cfg.write_text(text, encoding="utf-8")
                before = sorted(p.relative_to(plain).as_posix() for p in plain.rglob("*"))
                with contextlib.redirect_stdout(io.StringIO()):
                    with self.assertRaises(SystemExit) as stop:
                        install.install(plain, False, False, git_init=True, mcp=True)
                self.assertIn(fragment, str(stop.exception))
                self.assertEqual(before, sorted(p.relative_to(plain).as_posix()
                                                for p in plain.rglob("*")))
                self.assertFalse((plain / ".git").exists(), "the refusal precedes git init")
                self.assertFalse((plain / ".agentsflower").exists())
                self.assertEqual(cfg.read_text(encoding="utf-8"), text,
                                 "the refusing config itself is untouched")
        self.assertFalse((Path(self.tmp.name) / "registry.lock").exists(),
                         "the refusal precedes project registration")
        self.assertFalse((Path(self.tmp.name) / "registry.json").exists())

    def test_mcp_refusal_preflight_leaves_repo_untouched(self):
        """T-239 M-01: on an existing repository the same refusal precedes the
        .agentsflower/ writes, the AGENTS.md/.gitignore mutations, the initial
        commit and project registration."""
        cfg = self.repo / ".mcp.json"
        cfg.write_text("{not json", encoding="utf-8")
        head = sh(self.repo, "git", "rev-parse", "HEAD").stdout.strip()
        before = sorted(p.relative_to(self.repo).as_posix() for p in self.repo.rglob("*")
                        if ".git" not in p.parts)
        with contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit):
                install.install(self.repo, False, False, mcp=True)
        self.assertEqual(before, sorted(p.relative_to(self.repo).as_posix()
                                        for p in self.repo.rglob("*") if ".git" not in p.parts))
        self.assertEqual((self.repo / "AGENTS.md").read_text(encoding="utf-8"), OWN_AGENTS)
        self.assertEqual(sh(self.repo, "git", "rev-parse", "HEAD").stdout.strip(), head)
        self.assertEqual(sh(self.repo, "git", "status", "--porcelain").stdout.strip(),
                         "?? .mcp.json")
        self.assertFalse((Path(self.tmp.name) / "registry.lock").exists())
        self.assertFalse((Path(self.tmp.name) / "registry.json").exists())

    def test_update_repoints_managed_legacy_mcp_entry(self):
        """T-218 A-01: a managed .agentflow MCP entry moves to the canonical .agentsflower
        server - no duplicate, foreign servers and unrelated keys untouched; a second
        migration pass is a no-op."""
        cfg = self.repo / ".mcp.json"
        cfg.write_text(json.dumps({
            "note": "keep me",
            "mcpServers": {
                "agentflow": {"command": sys.executable,
                              "args": [str(self.repo / ".agentflow" / "tools" / "mcp_server.py")]},
                "other": {"command": "othertool", "args": ["--x"]},
            }}), encoding="utf-8")
        install.migrate_mcp_configs(install.Plan(False), self.repo)
        data = json.loads(cfg.read_text(encoding="utf-8"))
        self.assertEqual(data["note"], "keep me")
        self.assertNotIn("agentflow", data["mcpServers"], "the legacy entry is moved, not duplicated")
        self.assertEqual(data["mcpServers"]["other"], {"command": "othertool", "args": ["--x"]})
        self.assertEqual(data["mcpServers"]["agentsflower"]["args"],
                         [str(self.repo / ".agentsflower" / "tools" / "mcp_server.py")])
        plan = install.Plan(False)
        install.migrate_mcp_configs(plan, self.repo)
        self.assertEqual(plan.actions, [], "re-running the migration is a no-op")

    def test_update_mcp_migration_keeps_managed_canonical_and_refuses_conflicts(self):
        """T-218 A-01: an already-canonical managed entry stays; an unmanaged 'agentsflower'
        entry or malformed JSON stops before any write."""
        cfg = self.repo / ".mcp.json"
        canonical = {"command": sys.executable,
                     "args": [str(self.repo / ".agentsflower" / "tools" / "mcp_server.py")]}
        cfg.write_text(json.dumps({"mcpServers": {"agentsflower": canonical}}, indent=2) + "\n",
                       encoding="utf-8")
        plan = install.Plan(False)
        install.migrate_mcp_configs(plan, self.repo)
        self.assertEqual(plan.actions, [])
        self.assertEqual(json.loads(cfg.read_text(encoding="utf-8"))["mcpServers"]["agentsflower"],
                         canonical)
        cfg.write_text(json.dumps({"mcpServers": {"agentsflower": {"command": "other", "args": []}}}),
                       encoding="utf-8")
        with self.assertRaises(SystemExit):
            install.migrate_mcp_configs(install.Plan(False), self.repo)
        self.assertIn("other", json.loads(cfg.read_text(encoding="utf-8"))["mcpServers"]["agentsflower"]["command"])
        cfg.write_text("{not json", encoding="utf-8")
        with self.assertRaises(SystemExit):
            install.migrate_mcp_configs(install.Plan(False), self.repo)
        self.assertEqual(cfg.read_text(encoding="utf-8"), "{not json")

    def make_legacy_install(self, repo=None):
        """A committed legacy .agentflow installation holding real project-owned
        state and a Task File - what an interrupted migration leaves behind."""
        repo = repo or self.repo
        legacy = repo / ".agentflow"
        (legacy / "docs").mkdir(parents=True)
        (legacy / "docs" / "ai-handoff-protocol.md").write_text("legacy protocol\n", encoding="utf-8")
        (legacy / "docs" / "project-rules.md").write_text(REAL_RULES, encoding="utf-8")
        (legacy / "state").mkdir()
        (legacy / "state" / "tasks.md").write_text(install.STUBS["state/tasks.md"] + REAL_LEDGER_ROW,
                                                 encoding="utf-8")
        (legacy / "state" / "decisions.md").write_text(REAL_DECISIONS, encoding="utf-8")
        (legacy / "state" / "session-log.md").write_text(REAL_LOG, encoding="utf-8")
        (legacy / "tasks").mkdir()
        (legacy / "tasks" / "T-001-real-task.md").write_text(REAL_TASK, encoding="utf-8")
        sh(repo, "git", "add", "-A")
        sh(repo, "git", "commit", "-qm", "legacy install")

    def make_partial_canonical(self, repo=None):
        """A partial .agentsflower holding only install stubs in state/ - what an
        interrupted earlier migration leaves next to .agentflow."""
        repo = repo or self.repo
        partial = repo / ".agentsflower" / "state"
        partial.mkdir(parents=True)
        for name in ("tasks.md", "decisions.md", "session-log.md"):
            (partial / name).write_text(install.STUBS[f"state/{name}"], encoding="utf-8")

    def test_partial_migration_real_legacy_state_wins_over_stubs(self):
        """T-237 M-01: a partial .agentsflower holding only install stubs stands next
        to a legacy .agentflow with real ledger rows and Task Files. The real content
        becomes active in .agentsflower/, the losing stubs are preserved in the
        leftover directory - nothing is orphaned."""
        self.make_legacy_install()
        partial = self.repo / ".agentsflower" / "state"
        partial.mkdir(parents=True)
        for name in ("tasks.md", "decisions.md", "session-log.md"):
            (partial / name).write_text(install.STUBS[f"state/{name}"], encoding="utf-8")
        self.run_install(update=True)
        flow = self.repo / ".agentsflower"
        real_ledger = install.STUBS["state/tasks.md"] + REAL_LEDGER_ROW
        self.assertEqual((flow / "state" / "tasks.md").read_text(encoding="utf-8"), real_ledger)
        self.assertEqual((flow / "state" / "decisions.md").read_text(encoding="utf-8"), REAL_DECISIONS)
        self.assertEqual((flow / "state" / "session-log.md").read_text(encoding="utf-8"), REAL_LOG)
        self.assertTrue((flow / "tasks" / "T-001-real-task.md").is_file())
        self.assertEqual((flow / "docs" / "project-rules.md").read_text(encoding="utf-8"), REAL_RULES)
        self.assertFalse((self.repo / ".agentflow").exists())
        leftover = self.repo / ".agentflow-migrated-leftover"
        self.assertTrue(leftover.is_dir())
        self.assertEqual((leftover / "state" / "tasks.md").read_text(encoding="utf-8"),
                         install.STUBS["state/tasks.md"], "the losing stub is kept, not deleted")

    def test_partial_migration_keeps_richer_canonical_state(self):
        """T-237 M-02: the normal partial-migration case still lets canonical state win:
        a bigger non-stub canonical file beats the legacy one, while a bigger legacy
        file beats a smaller non-stub canonical file. Losers land in the leftover."""
        self.make_legacy_install()
        canonical_ledger = install.STUBS["state/tasks.md"] + REAL_LEDGER_ROW + (
            "| T-002 | second real task | 1 | tester | devin | review | T-001 | - | - | 2026-11-02 |\n")
        partial = self.repo / ".agentsflower" / "state"
        partial.mkdir(parents=True)
        (partial / "tasks.md").write_text(canonical_ledger, encoding="utf-8")
        (partial / "session-log.md").write_text("short\n", encoding="utf-8")
        self.run_install(update=True)
        flow = self.repo / ".agentsflower"
        self.assertEqual((flow / "state" / "tasks.md").read_text(encoding="utf-8"), canonical_ledger,
                         "the richer canonical ledger stays active")
        self.assertEqual((flow / "state" / "session-log.md").read_text(encoding="utf-8"), REAL_LOG,
                         "the bigger legacy file beats a smaller non-stub canonical file")
        self.assertEqual((flow / "state" / "decisions.md").read_text(encoding="utf-8"), REAL_DECISIONS)
        self.assertTrue((flow / "tasks" / "T-001-real-task.md").is_file())
        leftover = self.repo / ".agentflow-migrated-leftover"
        self.assertTrue(leftover.is_dir())
        self.assertEqual((leftover / "state" / "tasks.md").read_text(encoding="utf-8"),
                         install.STUBS["state/tasks.md"] + REAL_LEDGER_ROW)
        self.assertEqual((leftover / "state" / "session-log.md").read_text(encoding="utf-8"), "short\n")

    def test_clean_migration_renames_wholesale(self):
        """T-237 M-03: with no .agentsflower at all the legacy directory is renamed as
        one unit - project state and Task Files move along and no leftover appears."""
        self.make_legacy_install()
        self.run_install(update=True)
        flow = self.repo / ".agentsflower"
        self.assertEqual((flow / "state" / "tasks.md").read_text(encoding="utf-8"),
                         install.STUBS["state/tasks.md"] + REAL_LEDGER_ROW)
        self.assertEqual((flow / "state" / "session-log.md").read_text(encoding="utf-8"), REAL_LOG)
        self.assertTrue((flow / "tasks" / "T-001-real-task.md").is_file())
        self.assertFalse((self.repo / ".agentflow").exists())
        self.assertFalse(any(self.repo.glob(".agentflow-migrated-leftover*")))

    def test_interrupted_rename_retry_converges(self):
        """T-339 M-01: an injected failure on the wholesale .agentflow ->
        .agentsflower rename (migration step 1) leaves no partial state - the
        rename is atomic - and the plain re-run converges to the same tree as an
        uninterrupted migration."""
        self.make_legacy_install()
        legacy_before = self.tree_snapshot(self.repo / ".agentflow")
        ref = self.make_repo("reference")
        self.make_legacy_install(ref)
        with patch.object(Path, "rename",
                          self.rename_failing_on(self.repo / ".agentflow",
                                                 self.repo / ".agentsflower")):
            with self.assertRaises(OSError):
                self.run_install(update=True)
        self.assertFalse((self.repo / ".agentsflower").exists(),
                         "a failed rename leaves no partial .agentsflower behind")
        self.assertEqual(self.tree_snapshot(self.repo / ".agentflow"), legacy_before,
                         ".agentflow is untouched by the failed rename")
        self.run_install(update=True)
        self.run_install(update=True, repo=ref)
        self.assertEqual(self.tree_snapshot(self.repo), self.tree_snapshot(ref),
                         "the retried run converges to the uninterrupted tree")

    def test_interrupted_merge_loop_retry_converges(self):
        """T-339 M-05/M-02: an injected failure on the last merge-loop item
        (migration step 2, Nth item) leaves a docs-less .agentflow remnant next to
        a partial .agentsflower. The re-run resumes the merge: the Task File moves
        over, the populated ledger stays active - never an empty ledger - and the
        final tree equals an uninterrupted run's."""
        self.make_legacy_install()
        self.make_partial_canonical()
        ref = self.make_repo("reference")
        self.make_legacy_install(ref)
        self.make_partial_canonical(ref)
        with patch.object(Path, "rename",
                          self.rename_failing_on(self.repo / ".agentflow" / "tasks",
                                                 self.repo / ".agentsflower" / "tasks")):
            with self.assertRaises(OSError):
                self.run_install(update=True)
        # the partial state: earlier items moved, tasks/ and the state's losers remain
        self.assertTrue((self.repo / ".agentsflower" / "docs" / "ai-handoff-protocol.md").is_file())
        self.assertEqual((self.repo / ".agentsflower" / "state" / "tasks.md").read_text(encoding="utf-8"),
                         install.STUBS["state/tasks.md"] + REAL_LEDGER_ROW)
        self.assertTrue((self.repo / ".agentflow" / "tasks" / "T-001-real-task.md").is_file())
        self.run_install(update=True)  # no injection: the re-run finishes the merge
        self.run_install(update=True, repo=ref)
        self.assertEqual(self.tree_snapshot(self.repo), self.tree_snapshot(ref),
                         "the retried run converges to the uninterrupted tree")
        flow = self.repo / ".agentsflower"
        self.assertEqual((flow / "state" / "tasks.md").read_text(encoding="utf-8"),
                         install.STUBS["state/tasks.md"] + REAL_LEDGER_ROW,
                         "no empty ledger where a populated legacy ledger existed")
        self.assertTrue((flow / "tasks" / "T-001-real-task.md").is_file())

    def test_interrupted_merge_loop_first_item_retry(self):
        """T-339 M-05 edge: a failure on the first merge-loop item leaves .agentflow
        fully intact; the re-run converges to the uninterrupted tree."""
        self.make_legacy_install()
        self.make_partial_canonical()
        ref = self.make_repo("reference")
        self.make_legacy_install(ref)
        self.make_partial_canonical(ref)
        with patch.object(Path, "rename",
                          self.rename_failing_on(self.repo / ".agentflow" / "docs",
                                                 self.repo / ".agentsflower" / "docs")):
            with self.assertRaises(OSError):
                self.run_install(update=True)
        self.assertTrue((self.repo / ".agentflow" / "docs" / "ai-handoff-protocol.md").is_file())
        self.assertFalse((self.repo / ".agentsflower" / "docs").exists())
        self.run_install(update=True)
        self.run_install(update=True, repo=ref)
        self.assertEqual(self.tree_snapshot(self.repo), self.tree_snapshot(ref),
                         "the retried run converges to the uninterrupted tree")

    def test_interrupted_merge_swap_parked_loser_retry(self):
        """T-341 M-01/M-04: an injected failure inside _merge_protected's loser
        swap - after the canonical loser parked, before the legacy winner took
        its slot - leaves the real file and the parked stub side by side in
        .agentflow/state. The re-run finishes the swap: the populated ledger
        wins, the parked loser rejoins its legacy slot for the leftover, and
        the final tree equals an uninterrupted run's."""
        self.make_legacy_install()
        self.make_partial_canonical()
        ref = self.make_repo("reference")
        self.make_legacy_install(ref)
        self.make_partial_canonical(ref)
        with patch.object(Path, "rename",
                          self.rename_failing_on(self.repo / ".agentflow" / "state" / "tasks.md",
                                                 self.repo / ".agentsflower" / "state" / "tasks.md")):
            with self.assertRaises(OSError):
                self.run_install(update=True)
        # the parked-loser window: the stub is parked next to the real legacy file
        self.assertTrue((self.repo / ".agentflow" / "state" / "tasks.md.loser").is_file())
        self.assertEqual((self.repo / ".agentflow" / "state" / "tasks.md").read_text(encoding="utf-8"),
                         install.STUBS["state/tasks.md"] + REAL_LEDGER_ROW)
        self.assertFalse((self.repo / ".agentsflower" / "state" / "tasks.md").exists())
        self.run_install(update=True)  # no injection: the re-run finishes the swap
        self.run_install(update=True, repo=ref)
        self.assertEqual(self.tree_snapshot(self.repo), self.tree_snapshot(ref),
                         "the retried run converges to the uninterrupted tree")
        self.assertEqual((self.repo / ".agentsflower" / "state" / "tasks.md").read_text(encoding="utf-8"),
                         install.STUBS["state/tasks.md"] + REAL_LEDGER_ROW,
                         "no empty ledger where a populated legacy ledger existed")
        self.assertEqual((self.repo / ".agentflow-migrated-leftover" / "state" / "tasks.md").read_text(encoding="utf-8"),
                         install.STUBS["state/tasks.md"],
                         "the parked canonical loser lands in the leftover, preserved")

    def test_interrupted_merge_swap_loser_return_retry(self):
        """T-341 M-01/M-04: an injected failure on the swap's last rename - the
        legacy winner already sits in .agentsflower, the canonical loser stays
        parked as tasks.md.loser. The re-run rejoins the loser to its legacy
        slot instead of merging the marker file into the canonical tree, so
        the final tree equals an uninterrupted run's."""
        self.make_legacy_install()
        self.make_partial_canonical()
        ref = self.make_repo("reference")
        self.make_legacy_install(ref)
        self.make_partial_canonical(ref)
        with patch.object(Path, "rename",
                          self.rename_failing_on(self.repo / ".agentflow" / "state" / "tasks.md.loser",
                                                 self.repo / ".agentflow" / "state" / "tasks.md")):
            with self.assertRaises(OSError):
                self.run_install(update=True)
        # the loser-return window: the winner is in place, the loser still parked
        self.assertTrue((self.repo / ".agentflow" / "state" / "tasks.md.loser").is_file())
        self.assertFalse((self.repo / ".agentflow" / "state" / "tasks.md").exists())
        self.assertEqual((self.repo / ".agentsflower" / "state" / "tasks.md").read_text(encoding="utf-8"),
                         install.STUBS["state/tasks.md"] + REAL_LEDGER_ROW,
                         "the richer legacy file already took its canonical slot")
        self.run_install(update=True)  # no injection: the re-run finishes the swap
        self.run_install(update=True, repo=ref)
        self.assertEqual(self.tree_snapshot(self.repo), self.tree_snapshot(ref),
                         "the retried run converges to the uninterrupted tree")
        self.assertEqual((self.repo / ".agentflow-migrated-leftover" / "state" / "tasks.md").read_text(encoding="utf-8"),
                         install.STUBS["state/tasks.md"],
                         "the parked canonical loser lands in the leftover, preserved")
        self.assertFalse(any((self.repo / ".agentsflower").rglob("*.loser*")),
                         "no parking-marker file survives into the canonical tree")

    def test_interrupted_leftover_rmdir_empty_dir_aborts_and_recovers(self):
        """T-342 M-05: an injected rmdir failure on an .agentflow the merge just
        emptied aborts the run instead of manufacturing an empty leftover; the
        re-run removes the remnant and converges to the uninterrupted tree."""
        self.make_legacy_install()
        (self.repo / ".agentsflower" / "state").mkdir(parents=True)
        ref = self.make_repo("reference")
        self.make_legacy_install(ref)
        (ref / ".agentsflower" / "state").mkdir(parents=True)
        with patch.object(Path, "rmdir",
                          self.rmdir_failing_on(self.repo / ".agentflow")):
            with self.assertRaises(OSError):
                self.run_install(update=True)
        self.assertTrue((self.repo / ".agentflow").is_dir())
        self.assertFalse(any((self.repo / ".agentflow").iterdir()),
                         "the merge emptied .agentflow - nothing left to preserve")
        self.assertFalse(any(self.repo.glob(".agentflow-migrated-leftover*")),
                         "an emptied .agentflow is not kept as a leftover")
        self.run_install(update=True)
        self.run_install(update=True, repo=ref)
        self.assertEqual(self.tree_snapshot(self.repo), self.tree_snapshot(ref),
                         "the retried run converges to the uninterrupted tree")

    def test_interrupted_leftover_rmdir_nonempty_keeps_leftover(self):
        """T-342 M-05: an injected rmdir failure on a .agentflow still holding
        unmigrated losers takes the same leftover path a natural non-empty rmdir
        takes - the run completes, the remnant is kept, re-runs stay put."""
        self.make_legacy_install()
        self.make_partial_canonical()
        ref = self.make_repo("reference")
        self.make_legacy_install(ref)
        self.make_partial_canonical(ref)
        with patch.object(Path, "rmdir",
                          self.rmdir_failing_on(self.repo / ".agentflow")):
            self.run_install(update=True)  # caught: the leftover path handles it
        self.assertFalse((self.repo / ".agentflow").exists())
        self.assertTrue((self.repo / ".agentflow-migrated-leftover" / "state" / "tasks.md").is_file())
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-qm", "migration result")
        self.run_install(update=True)  # a committed re-run is a no-op - the leftover stays put
        self.run_install(update=True, repo=ref)
        self.assertEqual(self.tree_snapshot(self.repo), self.tree_snapshot(ref),
                         "the retried run converges to the uninterrupted tree")
        self.assertEqual([p.name for p in self.repo.glob(".agentflow-migrated-leftover*")],
                         [".agentflow-migrated-leftover"],
                         "successive re-runs create no duplicate leftover dirs")

    def test_interrupted_leftover_rename_retry_converges(self):
        """T-342 M-05/M-04: an injected failure on the .agentflow ->
        .agentflow-migrated-leftover rename leaves the remnant in place with its
        parked losers; the re-run re-merges idempotently and renames it once -
        one leftover holding the losers, no duplicate on further re-runs."""
        self.make_legacy_install()
        self.make_partial_canonical()
        ref = self.make_repo("reference")
        self.make_legacy_install(ref)
        self.make_partial_canonical(ref)
        with patch.object(Path, "rename",
                          self.rename_failing_on(self.repo / ".agentflow",
                                                 self.repo / ".agentflow-migrated-leftover")):
            with self.assertRaises(OSError):
                self.run_install(update=True)
            with self.assertRaises(OSError):
                self.run_install(update=True)  # a second interrupted run keeps the remnant
        self.assertEqual((self.repo / ".agentflow" / "state" / "tasks.md").read_text(encoding="utf-8"),
                         install.STUBS["state/tasks.md"],
                         "the canonical loser keeps its legacy slot across interrupted re-runs")
        self.assertEqual((self.repo / ".agentsflower" / "state" / "tasks.md").read_text(encoding="utf-8"),
                         install.STUBS["state/tasks.md"] + REAL_LEDGER_ROW,
                         "the richer legacy ledger already won and stays")
        self.assertFalse(any(self.repo.glob(".agentflow-migrated-leftover*")))
        self.run_install(update=True)  # no injection: the re-run finishes the leftover rename
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-qm", "migration result")
        self.run_install(update=True)  # a committed re-run is a no-op - no second leftover
        self.run_install(update=True, repo=ref)
        self.assertEqual(self.tree_snapshot(self.repo), self.tree_snapshot(ref),
                         "the retried run converges to the uninterrupted tree")
        self.assertEqual([p.name for p in self.repo.glob(".agentflow-migrated-leftover*")],
                         [".agentflow-migrated-leftover"],
                         "successive re-runs create no duplicate leftover dirs")
        self.assertEqual((self.repo / ".agentflow-migrated-leftover" / "state" / "tasks.md").read_text(encoding="utf-8"),
                         install.STUBS["state/tasks.md"],
                         "the losing stub lands in the leftover, preserved")

    def test_mcp_cursor_path_and_dry_run(self):
        self.assertEqual(self.plan_mcp(client="cursor", dry=True).actions, ["merge AgentsFlower MCP server into cursor config: " + str(self.repo / ".cursor" / "mcp.json")])
        self.assertFalse((self.repo / ".cursor").exists(), "dry-run creates nothing")
        self.plan_mcp(client="cursor")
        data = json.loads((self.repo / ".cursor" / "mcp.json").read_text(encoding="utf-8"))
        self.assertIn("agentsflower", data["mcpServers"])
        self.assertFalse((self.repo / ".mcp.json").exists(), "cursor writes its own config path")

    def test_refusals(self):
        plain = Path(self.tmp.name) / "plain"  # not a repository root (possibly inside an unrelated repository)
        plain.mkdir()
        with self.assertRaises(SystemExit):
            install.install(plain, False, True)
        sub = self.repo / "packages" / "web"  # a subfolder of the project repository
        sub.mkdir(parents=True)
        with self.assertRaises(SystemExit) as stop:
            install.install(sub, False, True)
        self.assertIn("--inside-repo", str(stop.exception))
        self.assertTrue(install.install(sub, False, True, inside_repo=True).actions)
        (self.repo / "docs").mkdir()
        (self.repo / "docs" / "ai-handoff-protocol.md").write_text("old\n", encoding="utf-8")
        (self.repo / "tools" / "gate.py").write_text("old\n", encoding="utf-8")
        with self.assertRaises(SystemExit) as stop:
            self.run_install()
        self.assertIn("root layout", str(stop.exception))

    def test_legacy_only_layout_refuses_plain_install(self):
        """G-01: a valid legacy .agentflow installation without .agentsflower refuses a
        plain install - an update is required - and nothing is written."""
        legacy = self.repo / ".agentflow" / "docs"
        legacy.mkdir(parents=True)
        (legacy / "ai-handoff-protocol.md").write_text("legacy\n", encoding="utf-8")
        before = sorted(p.relative_to(self.repo).as_posix() for p in self.repo.rglob("*") if ".git" not in p.parts)
        with self.assertRaises(SystemExit) as stop:
            self.run_install()
        self.assertIn("--update", str(stop.exception))
        after = sorted(p.relative_to(self.repo).as_posix() for p in self.repo.rglob("*") if ".git" not in p.parts)
        self.assertEqual(before, after)

    def test_both_layouts_refuse_update_before_git_init_and_registration(self):
        """G-02: a target holding both .agentsflower/ and .agentflow/ installations refuses
        --update, naming both directories, before Git initialization and project
        registration - also with --git-init - and nothing is written."""
        for d in (".agentsflower", ".agentflow"):
            dd = self.repo / d / "docs"
            dd.mkdir(parents=True)
            (dd / "ai-handoff-protocol.md").write_text(f"{d}\n", encoding="utf-8")
        before = sorted(p.relative_to(self.repo).as_posix() for p in self.repo.rglob("*") if ".git" not in p.parts)
        with self.assertRaises(SystemExit) as stop:
            self.run_install(update=True)
        self.assertIn(".agentsflower", str(stop.exception))
        self.assertIn(".agentflow", str(stop.exception))
        after = sorted(p.relative_to(self.repo).as_posix() for p in self.repo.rglob("*") if ".git" not in p.parts)
        self.assertEqual(before, after)
        plain = Path(self.tmp.name) / "both"  # both layouts, not a repository at all
        for d in (".agentsflower", ".agentflow"):
            dd = plain / d / "docs"
            dd.mkdir(parents=True)
            (dd / "ai-handoff-protocol.md").write_text("x\n", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit):
                install.install(plain, True, False, git_init=True)
        self.assertFalse((plain / ".git").exists(), "the refusal precedes git init")
        self.assertFalse((Path(self.tmp.name) / "registry.lock").exists(),
                         "the refusal precedes project registration")

    def test_git_init_installs_into_a_plain_folder(self):
        """--git-init without --workspace: a folder that is not a git work tree gets
        its repository, the template files, and an initial commit with a valid HEAD.
        The initial commit contains the installed files; unrelated files stay uncommitted."""
        plain = Path(self.tmp.name) / "plain"
        plain.mkdir()
        (plain / "app.py").write_text("print('hi')\n", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            plan = install.install(plain, False, False, git_init=True)
        self.assertTrue(any("git init" in a for a in plan.actions), plan.actions)
        self.assertTrue(any("git commit" in a for a in plan.actions), plan.actions)
        self.assertTrue((plain / ".git").is_dir())
        self.assertTrue((plain / ".agentsflower" / "VERSION").is_file())
        self.assertTrue(sh(plain, "git", "rev-parse", "--verify", "HEAD").stdout.strip())
        self.assertEqual(sh(plain, "git", "rev-parse", "--abbrev-ref", "HEAD").stdout.strip(), "main")
        self.assertIn("AgentsFlower", sh(plain, "git", "log", "-1", "--format=%s").stdout)
        tracked = sh(plain, "git", "ls-files").stdout
        self.assertIn("AGENTS.md", tracked)
        self.assertIn(".agentsflower/VERSION", tracked)
        self.assertNotIn("app.py", tracked, "unrelated files are preserved but not committed")
        self.assertTrue((plain / "app.py").exists())

    def test_git_init_dry_run_creates_nothing(self):
        """T-369 G-01: the scratch target cannot see an enclosing repository. It is
        created under the resolved temp root - the same path form the setUp
        GIT_CEILING_DIRECTORIES pins and git's cwd reports - and ambient GIT_*
        pointers are scrubbed, since a leaked GIT_DIR/GIT_WORK_TREE bypasses
        the ceiling and names a HEAD directly."""
        plain = Path(self.tmp.name).resolve() / "dry"
        plain.mkdir()
        env = {k: v for k, v in os.environ.items()
               if not k.startswith("GIT_") or k == "GIT_CEILING_DIRECTORIES"}
        with patch.dict(os.environ, env, clear=True):
            with contextlib.redirect_stdout(io.StringIO()):
                plan = install.install(plain, False, True, git_init=True)
        self.assertTrue(any("git init" in a for a in plan.actions), plan.actions)
        self.assertTrue(any("git commit" in a for a in plan.actions), plan.actions)
        self.assertFalse((plain / ".git").exists())
        self.assertFalse((plain / ".agentsflower").exists())

    def test_git_init_does_not_reinitialize_an_existing_repo(self):
        with contextlib.redirect_stdout(io.StringIO()):
            dry = install.install(self.repo, False, True, git_init=True)
        self.assertFalse(any("git init" in a for a in dry.actions), dry.actions)
        self.assertFalse(any("git commit" in a for a in dry.actions), dry.actions)
        plan = self.run_install()
        self.assertFalse(any("git init" in a for a in plan.actions), plan.actions)
        self.assertFalse(any("git commit" in a for a in plan.actions), plan.actions)

    def test_initial_commit_excludes_foreign_staged_files(self):
        """T-241 F-01/F-02: on a repository without commits the initial commit contains
        only the files the install placed; files staged before the install keep their
        staged state and their staged contents (a commit of the whole index would
        sweep them in)."""
        repo = Path(self.tmp.name) / "fresh"
        repo.mkdir()
        sh(repo, "git", "init", "-q", "-b", "main")
        sh(repo, "git", "config", "user.email", "t@example.invalid")
        sh(repo, "git", "config", "user.name", "t")
        (repo / "docs").mkdir()
        (repo / "docs" / "draft.md").write_text("foreign draft\n", encoding="utf-8")
        (repo / "staged.txt").write_text("staged version\n", encoding="utf-8")
        sh(repo, "git", "add", "docs/draft.md", "staged.txt")
        (repo / "staged.txt").write_text("worktree version\n", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            plan = install.install(repo, False, False)
        self.assertTrue(any("git commit" in a for a in plan.actions), plan.actions)
        committed = sh(repo, "git", "show", "--pretty=", "--name-only", "HEAD").stdout.split()
        self.assertTrue(committed)
        self.assertIn(".agentsflower/VERSION", committed)
        self.assertNotIn("docs/draft.md", committed)
        self.assertNotIn("staged.txt", committed)
        status = sh(repo, "git", "status", "--porcelain").stdout.splitlines()
        self.assertEqual(sorted(line[3:] for line in status), ["docs/draft.md", "staged.txt"],
                         "only the foreign files stay uncommitted; the installed files are committed clean")
        self.assertIn("staged version", sh(repo, "git", "show", ":staged.txt").stdout)
        self.assertEqual((repo / "staged.txt").read_text(encoding="utf-8"), "worktree version\n")

    def test_failed_copy_rolls_back_and_plain_retry_installs(self):
        """T-240 R-01/R-02: an OSError partway through the owned-file copy loop
        undoes what the failed run wrote (a leftover docs/ai-handoff-protocol.md
        would otherwise make the re-run refuse 'already holds AgentsFlower'), so
        a plain re-run installs a correct tree with no manual deletion."""
        real_copy = install.Plan.copy
        calls = {"n": 0}

        def flaky_copy(plan, src, dst, what):
            calls["n"] += 1
            if calls["n"] == 5:
                raise OSError(28, "simulated disk full")
            return real_copy(plan, src, dst, what)

        with patch.object(install.Plan, "copy", flaky_copy):
            with self.assertRaises(OSError):
                self.run_install()
        self.assertFalse((self.repo / ".agentsflower").exists(),
                         "the failed run leaves no half-installed tree behind")
        self.assertEqual((self.repo / "AGENTS.md").read_text(encoding="utf-8"), OWN_AGENTS)
        self.assertEqual(sh(self.repo, "git", "status", "--porcelain").stdout.strip(), "")
        plan = self.run_install()
        self.assertTrue(plan.actions)
        for rel in ("VERSION", "docs/ai-handoff-protocol.md", "tools/gate.py",
                    "state/tasks.md", "docs/project-rules.md"):
            self.assertTrue((self.repo / ".agentsflower" / rel).is_file(), rel)
        self.assertIn(install.BEGIN, (self.repo / "AGENTS.md").read_text(encoding="utf-8"))
        self.assertEqual((self.repo / "tasks" / "plan.md").read_text(encoding="utf-8"),
                         "own task notes\n")

    def test_failed_write_restores_preexisting_user_files(self):
        """T-240 R-03: a failure during Plan.write rolls back installer-owned
        writes only - AGENTS.md, already merged by the same run, gets its
        original user content back - and the plain re-run then completes."""
        real_write = install.Plan.write

        def flaky_write(plan, path, text, what):
            if path.name == "CLAUDE.md":
                raise OSError(13, "simulated permission denied")
            return real_write(plan, path, text, what)

        with patch.object(install.Plan, "write", flaky_write):
            with self.assertRaises(OSError):
                self.run_install()
        self.assertEqual((self.repo / "AGENTS.md").read_text(encoding="utf-8"), OWN_AGENTS,
                         "the pre-existing user file is restored, not deleted or left merged")
        self.assertFalse((self.repo / ".agentsflower").exists())
        self.assertEqual(sh(self.repo, "git", "status", "--porcelain").stdout.strip(), "")
        plan = self.run_install()
        self.assertTrue(plan.actions)
        self.assertTrue((self.repo / ".agentsflower" / "VERSION").is_file())
        self.assertIn(install.BEGIN, (self.repo / "AGENTS.md").read_text(encoding="utf-8"))
        self.assertIn(install.BEGIN, (self.repo / "CLAUDE.md").read_text(encoding="utf-8"))


class WorkspaceInstallTests(unittest.TestCase):
    """A folder with several repositories and its own files, like a real multi-repository workspace."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.machine_env = patch.dict(os.environ, {
            "AGENTFLOW_MACHINE_STATE_DIR": self.tmp.name,
            "GIT_CEILING_DIRECTORIES": str(Path(self.tmp.name).resolve()),
        })
        self.machine_env.start()
        self.addCleanup(self.machine_env.stop)
        self.ws = Path(self.tmp.name) / "workspace"
        for name in ("api", "web"):
            r = self.ws / name
            r.mkdir(parents=True)
            sh(r, "git", "init", "-q", "-b", "master")
            sh(r, "git", "config", "user.email", "t@example.invalid")
            sh(r, "git", "config", "user.name", "t")
            (r / "AGENTS.md").write_text(f"{name} rules\n", encoding="utf-8")
            sh(r, "git", "add", "-A")
            sh(r, "git", "commit", "-qm", "init")
        (self.ws / "AGENTS.md").write_text(OWN_AGENTS, encoding="utf-8")
        (self.ws / "tools").mkdir()
        (self.ws / "tools" / "start.ps1").write_text("# own\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def run_install(self, **kw):
        with contextlib.redirect_stdout(io.StringIO()):
            return install.install(self.ws, kw.pop("update", False), kw.pop("dry", False), **kw)

    def test_refusals_explain_the_workspace_options(self):
        with self.assertRaises(SystemExit) as stop:
            self.run_install()
        self.assertIn("--workspace --git-init", str(stop.exception))
        with self.assertRaises(SystemExit) as stop:
            self.run_install(workspace=True)
        self.assertIn("--git-init", str(stop.exception))
        with self.assertRaises(SystemExit):
            self.run_install(workspace=True, git_init=True, repos=["api", "mobile"])

    def test_dry_run_creates_nothing(self):
        plan = self.run_install(workspace=True, git_init=True, dry=True)
        self.assertTrue(any("git init" in a for a in plan.actions))
        self.assertFalse((self.ws / ".git").exists())
        self.assertFalse((self.ws / ".agentsflower").exists())

    def test_install_and_update(self):
        heads = {r: sh(self.ws / r, "git", "rev-parse", "HEAD").stdout for r in ("api", "web")}
        self.run_install(workspace=True, git_init=True)
        self.assertTrue((self.ws / ".git").exists())
        self.assertEqual(json.loads((self.ws / ".agentsflower" / "workspace.json").read_text(encoding="utf-8")),
                         {"repos": ["api", "web"]})
        ignore = (self.ws / ".gitignore").read_text(encoding="utf-8")
        self.assertIn("/api/", ignore)
        self.assertIn("/web/", ignore)
        self.assertTrue((self.ws / "AGENTS.md").read_text(encoding="utf-8").startswith(OWN_AGENTS.rstrip("\n")))
        self.assertEqual((self.ws / "tools" / "start.ps1").read_text(encoding="utf-8"), "# own\n")
        for r in ("api", "web"):
            self.assertEqual((self.ws / r / "AGENTS.md").read_text(encoding="utf-8"), f"{r} rules\n")
            self.assertEqual(sh(self.ws / r, "git", "rev-parse", "HEAD").stdout, heads[r])
            self.assertFalse((self.ws / r / ".agentsflower").exists())
        tracked = sorted(set(p.split("/")[0] for p in sh(self.ws, "git", "ls-files").stdout.split()))
        self.assertEqual(tracked, [".agentsflower", ".claude", ".gitignore", "AGENTS.md", "CLAUDE.md"],
                         "the memory repository tracks AgentsFlower files only, not tools/ or the repositories")
        self.assertEqual(self.run_install(update=True).actions, [])


class TemplateEntryPointTests(unittest.TestCase):
    """The template's own entry points carry exactly what install.py writes into a project."""

    def test_entry_points_match_installer(self):
        self.assertIn(install.agents_block(), (TEMPLATE / "AGENTS.md").read_text(encoding="utf-8"))
        self.assertIn(install.claude_block(), (TEMPLATE / "CLAUDE.md").read_text(encoding="utf-8"))
        self.assertIn(install.gitignore_block(), (TEMPLATE / ".gitignore").read_text(encoding="utf-8"))
        for name in install.COMMANDS:
            self.assertEqual((TEMPLATE / ".claude" / "commands" / f"{name}.md").read_text(encoding="utf-8"),
                             install.command_pointer(name))
            self.assertTrue((FLOW / "commands" / f"{name}.md").exists())


if __name__ == "__main__":
    unittest.main()
