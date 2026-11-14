"""Executable Checks contract (F02a): `## Checks` bullets must wrap their command in
backticks so gate.commands() parses them; a developer task that parses to zero
executable commands fails verification diagnosably instead of passing unchecked; a
failing check command refuses exactly as before; and a Studio-registered Task File
walks register -> parse -> verify end to end."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

FLOW = Path(__file__).resolve().parent.parent
PY = sys.executable
sys.path.insert(0, str(FLOW / "tools"))
import studio  # noqa: E402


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


def task_text(checks=('- `python -c "print(1)"` - probe',), worktree=""):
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

nothing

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


if __name__ == "__main__":
    unittest.main()
