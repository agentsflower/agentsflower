"""Executable Checks contract (F02a): `## Checks` bullets must wrap their command in
backticks so gate.commands() parses them; a developer task that parses to zero
executable commands fails verification diagnosably instead of passing unchecked; a
failing check command refuses exactly as before; and a Studio-registered Task File
walks register -> parse -> verify end to end.
F02b: the Model effort a generated/API task declares must cross the launch boundary -
register -> parse -> resolved worker argv - without being dropped, defaulted or rewritten."""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

FLOW = Path(__file__).resolve().parent.parent
PY = sys.executable
sys.path.insert(0, str(FLOW / "tools"))
import run_task  # noqa: E402
import studio  # noqa: E402


def clean_args(**update):
    cleared = {f"AGENTFLOW_{t.upper()}_ARGS": "" for t in ("codex", "claude", "agy", "devin")}
    cleared.update(update)
    return patch.dict(os.environ, cleared)


def sh(cwd, *cmd, check=True):
    p = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and p.returncode:
        raise AssertionError(f"{' '.join(map(str, cmd))} failed in {cwd}:\n{p.stdout}\n{p.stderr}")
    return p


def new_repo(path, file="README.md"):
    path.mkdir(parents=True, exist_ok=True)
    sh(path, "git", "init", "-q", "-b", "master")
    sh(path, "git", "config", "user.email", "t@example.invalid")
    sh(path, "git", "config", "user.name", "t")
    (path / file).write_text("base\n", encoding="utf-8")
    sh(path, "git", "add", "-A")
    sh(path, "git", "commit", "-qm", "init")


def task_text(checks=('- `python -c "print(1)"` - probe',), worktree="", setup="nothing"):
    return f"""# T-001: Probe

Role: developer
Tool: codex
Stage: 1
Depends on: none
Branch: t-001-probe
Worktree: {worktree}
Independent check: none - end-to-end probe
Resume: none

## Goal

Probe.

## Allowed files

- `src/`

## Do not touch

- `.agentsflower/`

## Setup

{setup}

## Port

nothing

## Rebuild together

nothing

## Acceptance criteria

- [ ] P-01: the probe file exists.

## Checks

{chr(10).join(checks)}

## Result
"""


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)

    def tearDown(self):
        sh(self.base, "git", "--version")  # keep Windows handles calm before cleanup
        self.tmp.cleanup()

    def install_tools(self, root):
        flow = root / ".agentsflower"
        shutil.copytree(FLOW / "tools", flow / "tools", ignore=shutil.ignore_patterns("__pycache__"))
        (flow / "tasks").mkdir(parents=True)
        (flow / "state").mkdir()
        return flow

    def tool(self, root, name, *args, check=True):
        return sh(root, PY, "-X", "utf8", root / ".agentsflower" / "tools" / name, *args, check=check)

    def start_attempt(self, root, tid="T-001", checkouts=True):
        """What run-task.ps1 records and creates: the attempt baseline and the worktrees from 'checkouts'."""
        out = root / ".agentsflower" / "task.json"
        self.tool(root, "gate.py", "task", tid, "--out", out)
        t = json.loads(out.read_text(encoding="utf-8"))
        out.unlink()
        rt = root / ".agentsflower" / "tasks" / ".runtime"
        rt.mkdir(parents=True, exist_ok=True)
        (rt / f"{tid}.json").write_text(json.dumps({"taskId": tid, "attempts": [
            {"n": 1, "status": "exited", "exitCode": 0, "baseline": t["baseline"]}]}), encoding="utf-8")
        if checkouts:
            for c in t["checkouts"]:
                Path(c["path"]).parent.mkdir(parents=True, exist_ok=True)
                if "branch" in c:
                    sh(c["repo"], "git", "worktree", "add", c["path"], "-b", c["branch"])
                else:
                    sh(c["repo"], "git", "worktree", "add", "--detach", c["path"], c["sha"])
        return t

    def commit_in(self, path, rel, content="probe\n"):
        f = Path(path) / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(content, encoding="utf-8")
        sh(path, "git", "add", "-A")
        sh(path, "git", "commit", "-qm", "[T-001] feat: probe")
        return sh(path, "git", "rev-parse", "HEAD").stdout.strip()

    def dev_project(self, file="README.md", **task_kwargs):
        """A single-repository project with a developer task, an exited attempt and a worktree."""
        root = self.base / "project"
        new_repo(root, file=file)
        flow = self.install_tools(root)
        wt = self.base / "wt" / "project-t-001-probe"
        (flow / "tasks" / "T-001-probe.md").write_text(task_text(worktree=str(wt), **task_kwargs), encoding="utf-8")
        self.start_attempt(root)
        return root, wt

    def dev_result(self, root, sha, tid="T-001", criterion="P-01"):
        """The worker's Result: outcome, artifact SHA and a pass line per required criterion."""
        p = next((root / ".agentsflower" / "tasks").glob(f"{tid}-*.md"))
        p.write_text(p.read_text(encoding="utf-8") +
                     f"Outcome: completed\nChange: {sha}\nCriteria:\n"
                     f"- {criterion}: pass - evidence: src/probe.txt\n", encoding="utf-8")


class ExecutableChecksTests(Base):
    """F02a/C-01..C-04: the ## Checks contract is executable - zero parsed commands
    refuse diagnosably, and a failing command refuses on the existing check-failure path."""

    def test_zero_executable_commands_fails_verify(self):
        """C-03: plain (non-backticked) bullets parse to no commands; the task cannot pass unchecked."""
        root, wt = self.dev_project(checks=("- python -c \"print(1)\" - probe",))
        sha = self.commit_in(wt, "src/probe.txt")
        self.dev_result(root, sha)
        r = self.tool(root, "gate.py", "verify", "T-001", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("no executable commands", r.stdout + r.stderr, r.stdout + r.stderr)

    def test_empty_checks_section_fails_verify(self):
        """C-03: no ## Checks bullets at all is the same diagnosable refusal, not a silent pass."""
        root, wt = self.dev_project(checks=("- none",))
        sha = self.commit_in(wt, "src/probe.txt")
        self.dev_result(root, sha)
        r = self.tool(root, "gate.py", "verify", "T-001", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("no executable commands", r.stdout + r.stderr, r.stdout + r.stderr)

    def test_failing_check_command_refuses(self):
        """C-04: a failing check command still refuses the artifact (existing path, unchanged)."""
        root, wt = self.dev_project(checks=('- `python -c "import sys;sys.exit(3)"` - always fails',))
        sha = self.commit_in(wt, "src/probe.txt")
        self.dev_result(root, sha)
        r = self.tool(root, "gate.py", "verify", "T-001", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("check failed (exit", r.stdout + r.stderr, r.stdout + r.stderr)

    def test_register_parse_verify_walk(self):
        """C-01, C-02, C-05: a pool-registered Task File parses to real commands and verifies."""
        root = self.base / "project"
        new_repo(root)
        flow = self.install_tools(root)
        reg = studio.register_task_pool(root, [{
            "id": "T-001", "title": "Registered probe", "role": "developer",
            "tool": "devin", "model": "swe-2-high", "skills": [],
            "goal": "Probe.", "allowed_files": ["src/"],
            "criteria": ["C-01: the probe file exists."],
            "checks": ["python -c \"print(1)\""],
        }])
        self.assertTrue(reg.get("ok"), reg)
        task_file = next((flow / "tasks").glob("T-001-*.md"))
        text = task_file.read_text(encoding="utf-8")
        # Fixture scope: registration hardcodes the tester requirement; the walk covers parse + verify.
        task_file.write_text(text.replace("Independent check: tester",
                                          "Independent check: none - end-to-end registration probe"),
                             encoding="utf-8")
        t = self.start_attempt(root)
        self.assertEqual(t["checks"], ['python -c "print(1)"'])
        wt = Path(t["checkouts"][0]["path"])
        sha = self.commit_in(wt, "src/probe.txt")
        self.dev_result(root, sha, criterion="C-01")
        r = self.tool(root, "gate.py", "verify", "T-001", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("check exit 0", r.stdout)


class EffortPassthroughTests(Base):
    """F02b/E-01..E-04: a declared model+effort reaches the launch boundary intact - the
    registered Task File carries it on the contract `Model:` line, gate.parse picks it up
    and the resolved worker argv shows it; not dropped, defaulted or rewritten."""

    def parsed(self, root, tid="T-001"):
        out = root / ".agentsflower" / "task.json"
        self.tool(root, "gate.py", "task", tid, "--out", out)
        t = json.loads(out.read_text(encoding="utf-8"))
        out.unlink()
        return t

    def register(self, root, **task):
        reg = studio.register_task_pool(root, [{
            "id": "T-001", "title": "Effort passthrough", "role": "developer",
            "tool": "claude", "model": "claude-opus-5.5", "effort": "max",
            "skills": [], "goal": "Probe.", "allowed_files": ["src/"],
            "criteria": ["C-01: the probe file exists."],
            "checks": ['python -c "print(1)"'], **task,
        }])
        self.assertTrue(reg.get("ok"), reg)

    def test_registered_effort_reaches_worker_argv(self):
        """E-01, E-04: a pool task's non-default effort lands in the resolved argv, not just the parse."""
        root = self.base / "project"
        new_repo(root)
        self.install_tools(root)
        self.register(root)
        task_file = next((root / ".agentsflower" / "tasks").glob("T-001-*.md"))
        self.assertIn("Model: claude-opus-5.5, effort=max", task_file.read_text(encoding="utf-8"))
        t = self.parsed(root)
        self.assertEqual((t["model"], t["effort"]), ("claude-opus-5.5", "max"))
        with clean_args():
            argv = run_task.tool_argv("claude", "developer", "<prompt>", t["model"], t["effort"])
        self.assertEqual(argv[argv.index("--model") + 1], "claude-opus-5.5")
        self.assertEqual(argv[argv.index("--effort") + 1], "max")

    def test_devin_effort_tier_rides_the_model_id(self):
        """E-01: devin takes no effort flag - the declared tier reaches argv inside --model."""
        root = self.base / "project"
        new_repo(root)
        self.install_tools(root)
        self.register(root, tool="devin", model="swe-2-max")
        t = self.parsed(root)
        self.assertEqual((t["model"], t["effort"]), ("swe-2-max", "max"))
        with clean_args(), contextlib.redirect_stderr(io.StringIO()):
            argv = run_task.tool_argv("devin", "developer", "<prompt>", t["model"], t["effort"])
        self.assertEqual(argv[argv.index("--model") + 1], "swe-2-max")
        self.assertNotIn("--effort", argv)

    def test_unspecified_model_keeps_tool_default(self):
        """E-02: no Model line -> (None, None) -> no model/effort flags; the tool default rules."""
        root = self.base / "project"
        new_repo(root)
        flow = self.install_tools(root)
        (flow / "tasks" / "T-001-probe.md").write_text(
            task_text(worktree=str(self.base / "wt")), encoding="utf-8")
        t = self.parsed(root)
        self.assertEqual((t["model"], t["effort"]), (None, None))
        with clean_args():
            argv = run_task.tool_argv("claude", "developer", "<prompt>", t["model"], t["effort"])
        self.assertNotIn("--model", argv)
        self.assertNotIn("--effort", argv)

    def test_malformed_model_still_refuses(self):
        """E-03: parse_model's refusal rules are unchanged - a placeholder is never a literal
        model, and a malformed effort part resolves to the tool default."""
        root = self.base / "project"
        new_repo(root)
        flow = self.install_tools(root)
        for tid, model_line, want in (
            ("T-001", "Model: <model>", (None, None)),
            ("T-002", "Model: swe-2-max, effort", ("swe-2-max", None)),
        ):
            (flow / "tasks" / f"{tid}-probe.md").write_text(
                task_text(worktree=str(self.base / "wt")).replace("# T-001", f"# {tid}")
                .replace("t-001-probe", f"{tid.lower()}-probe")
                .replace("Tool: codex", f"Tool: codex\n{model_line}"), encoding="utf-8")
            t = self.parsed(root, tid)
            self.assertEqual((t["model"], t["effort"]), want, tid)


class IntegratedSetupLinkTests(Base):
    """T-446 L-01..L-03: the integrated check materializes each `## Setup - link:` entry as a
    junction inside the trial-merge tree after checkout and before the Checks run, and unlinks it
    before `git worktree remove` - a remove follows the junction and would empty the main-folder
    target (the 2.11.4 hazard)."""

    def link_project(self, checks):
        """A dev_project whose task declares `- link: dep/assets`. The target lives only in the main
        folder (never committed - the node_modules shape, gitignored so the junction stays invisible
        to `git status`), and the worktree gets the junction the launcher creates at init."""
        root = self.base / "project"
        new_repo(root)
        (root / ".gitignore").write_text("dep/\n", encoding="utf-8")
        sh(root, "git", "add", ".gitignore")
        sh(root, "git", "commit", "-qm", "ignore linked deps")
        flow = self.install_tools(root)
        wt = self.base / "wt" / "project-t-001-probe"
        (flow / "tasks" / "T-001-probe.md").write_text(
            task_text(checks=checks, worktree=str(wt), setup="- link: dep/assets"), encoding="utf-8")
        self.start_attempt(root)
        target = root / "dep" / "assets"
        target.mkdir(parents=True)
        (target / "marker.txt").write_text("linked\n", encoding="utf-8")
        (wt / "dep").mkdir()
        run_task.make_link(target, wt / "dep" / "assets")  # what init_workdir does for the worktree
        sha = self.commit_in(wt, "src/probe.txt")
        self.dev_result(root, sha)
        return root, target

    def test_link_setup_is_visible_to_the_integrated_check(self):
        """L-01 + L-02: the check observes the linked resource inside the trial-merge tree, and the
        main-folder target is intact after the trial worktree is gone."""
        check = ('- `python -c "import pathlib,sys;sys.exit('
                 "0 if pathlib.Path('dep/assets/marker.txt').is_file() else 1)\"` - linked resource visible")
        root, target = self.link_project(checks=(check,))
        r = self.tool(root, "gate.py", "done", "T-001", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue((target / "marker.txt").is_file(),
                        "the junction unlink must happen before worktree removal, not through it")
        self.assertTrue(target.is_dir() and not target.is_symlink())

    def test_link_target_survives_a_failing_check(self):
        """L-02 on the error path: base_failing also materializes the link, and the finally unlinks
        it even though the check fails - the main-folder contents stay intact."""
        root, target = self.link_project(checks=('- `python -c "import sys;sys.exit(3)"` - always fails',))
        r = self.tool(root, "gate.py", "done", "T-001", check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("pre-existing", r.stdout + r.stderr)
        self.assertTrue((target / "marker.txt").is_file(),
                        "junction cleanup must not empty the main-folder target")
        self.assertTrue(target.is_dir() and not target.is_symlink())


if __name__ == "__main__":
    unittest.main()
