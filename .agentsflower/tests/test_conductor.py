"""conductor.ps1 end to end in real PowerShell, with a fake tick.py and fake tools (skipped where pwsh is missing).
A real round spawns a short-lived hidden session: the fake tool prints a usage limit and exits."""
import ctypes
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

FLOW = Path(__file__).resolve().parents[1]
PWSH = shutil.which("pwsh")

FAKE_TICK = r'''
import json, os, sys
from pathlib import Path
root = Path(__file__).resolve().parents[2]
rt = Path(__file__).resolve().parents[1] / "tasks" / ".runtime"
# the call log lives at the project root so a --dry-run never materializes .runtime itself
with open(root / "tick-calls.txt", "a", encoding="utf-8") as f:
    f.write(" ".join(sys.argv[1:]).replace("\n", " ") + "\n")
if sys.argv[1] == "run":
    print((rt / "report.json").read_text(encoding="utf-8") if (rt / "report.json").exists() else "{}")
elif sys.argv[1] == "next-orchestrator":
    print(os.environ.get("FAKE_NEXT", ""))
'''

FAKE_TOOL = "@echo off\r\necho args: %*\r\necho ERROR: You've hit your usage limit. Try again at 3:30 PM.\r\nexit /b 1\r\n"
FAKE_DISABLED_TOOL = ("@echo off\r\necho args: %*\r\n"
                      "echo Your organization has disabled Claude subscription access for Claude Code. "
                      "Use an Anthropic API key instead, or ask your admin to enable access\r\nexit /b 1\r\n")

NEED = {"task": "T-7", "action": "need", "detail": "tester Outcome completed, Verdict fail: decide on T-6"}
FLOW_NAME = ".agentsflower"  # the canonical layout the installer writes


@unittest.skipUnless(PWSH and os.name == "nt", "PowerShell 7 on Windows needed")
class ConductorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.make_fixture(FLOW_NAME)

    def make_fixture(self, flow_name):
        self.flow = self.root / flow_name
        tools = self.flow / "tools"
        tools.mkdir(parents=True)
        (self.flow / "state").mkdir()
        shutil.copy(FLOW / "tools" / "conductor.ps1", tools)
        shutil.copy(FLOW / "tools" / "conductor-panel.ps1", tools)
        shutil.copy(FLOW / "tools" / "machine_capacity.py", tools)
        for helper in ("paths.py", "limit_detection.py", "quota_groups.py"):  # the conductor's shared tools
            shutil.copy(FLOW / "tools" / helper, tools)
        (tools / "tick.py").write_text(FAKE_TICK, encoding="utf-8")
        self.rt = self.flow / "tasks" / ".runtime"
        self.rt.mkdir(parents=True)
        for tool in ("codex", "devin"):
            (self.root / f"fake-{tool}.cmd").write_text(FAKE_TOOL, encoding="ascii")
        (self.root / "fake-claude.cmd").write_text(FAKE_DISABLED_TOOL, encoding="ascii")

    def tearDown(self):
        for _ in range(20):  # a session window may still hold its log for a moment
            try:
                self.tmp.cleanup()
                return
            except OSError:
                time.sleep(0.5)

    def report(self, needs=(), live=None, acted=()):
        rep = {"at": "2026-10-08T12:00:00Z", "reportOnly": False, "live": live, "acted": list(acted), "would": [],
               "needs": list(needs), "waits": [], "nextOrchestrator": "", "limited": {}}
        (self.rt / "report.json").write_text(json.dumps(rep), encoding="utf-8")

    def conduct(self, *args, next_tool="codex", env_extra=None):
        env = {k: v for k, v in os.environ.items() if not k.startswith("AGENTFLOW_")}
        env.update({"AGENTFLOW_PYTHON": sys.executable, "FAKE_NEXT": next_tool,
                    "AGENTFLOW_MACHINE_STATE_DIR": str(self.root / "machine"),
                    "AGENTFLOW_CLAUDE": str(self.root / "fake-claude.cmd"),
                    "AGENTFLOW_CODEX": str(self.root / "fake-codex.cmd"), "AGENTFLOW_DEVIN": str(self.root / "fake-devin.cmd")})
        env.update(env_extra or {})
        r = subprocess.run([PWSH, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                            str(self.flow / "tools" / "conductor.ps1"), "-Once", "-NoNotify", *args],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("round failed", r.stdout + r.stderr)
        return r.stdout

    def state(self):
        p = self.rt / "conductor.json"
        return json.loads(p.read_text(encoding="utf-8-sig")) if p.exists() else {}

    def wait_finished(self, n):
        for _ in range(120):
            s = self.state().get("session") or {}
            if s.get("n") == n and s.get("finishedAt"):
                return s
            time.sleep(0.5)
        self.fail(f"session {n} did not finish: {self.state()}")

    def calls(self):
        p = self.root / "tick-calls.txt"
        return p.read_text(encoding="utf-8").splitlines() if p.exists() else []

    @staticmethod
    def nt_alive(pid):
        k = ctypes.windll.kernel32
        h = k.OpenProcess(0x1000, False, int(pid))  # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return False
        try:
            code = ctypes.c_ulong()
            return bool(k.GetExitCodeProcess(h, ctypes.byref(code))) and code.value == 259  # STILL_ACTIVE
        finally:
            k.CloseHandle(h)

    @staticmethod
    def main_window(pid):
        """The process's main window handle; 0 for a hidden or headless console (conhost/CREATE_NO_WINDOW)."""
        r = subprocess.run(["powershell", "-NoProfile", "-Command",
                            f"(Get-Process -Id {int(pid)} -ErrorAction Stop).MainWindowHandle.ToString()"],
                           capture_output=True, text=True, timeout=30)
        return r.stdout.strip()

    def test_background_session_is_hidden_and_cannot_hang_on_stdin(self):
        """A-01/A-03: the spawned Orchestrator session owns no visible window (MainWindowHandle 0),
        and its stdin is closed - the fake tool's `set /p` gets EOF at once instead of blocking
        forever on console input, so an interactive prompt can never hang the session silently."""
        (self.root / "fake-codex.cmd").write_text(
            "@echo off\r\nset /p X=prompt: \r\necho stdin-read:%X%\r\n"
            "ping -n 6 127.0.0.1 >nul\r\nexit /b 0\r\n", encoding="ascii")
        self.report(needs=[NEED])
        self.conduct()
        s = {}
        for _ in range(60):
            s = self.state().get("session") or {}
            if s.get("finishedAt") or (s.get("pid") and self.nt_alive(s["pid"])):
                break
            time.sleep(0.25)
        self.assertTrue(s.get("pid"), f"no session pid recorded: {self.state()}")
        hwnd = self.main_window(s["pid"]) if not s.get("finishedAt") else "0"
        self.assertEqual(hwnd, "0", f"session pid {s['pid']} owns a visible window (handle {hwnd})")
        fin = self.wait_finished(1)
        self.assertEqual(fin["tool"], "codex")
        self.assertFalse(fin["limitHit"])
        self.assertEqual(fin["exitCode"], 0)
        log = Path(fin["log"]).read_text(encoding="utf-8", errors="replace")
        self.assertIn("stdin-read:", log, "set /p never returned - closed stdin did not reach the tool")

    def test_panel_start_runs_the_conductor_hidden_and_status_sees_it(self):
        """A-01/A-03: -Start launches the conductor with no window (not a minimized one), the panel
        still reports it running, and -Stop still stops it."""
        self.report()
        panel = self.flow / "tools" / "conductor-panel.ps1"
        env = {k: v for k, v in os.environ.items() if not k.startswith("AGENTFLOW_")}
        env.update({"AGENTFLOW_PYTHON": sys.executable,
                    "AGENTFLOW_MACHINE_STATE_DIR": str(self.root / "machine")})
        r = subprocess.run([PWSH, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(panel),
                            "-Start"], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", env=env, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("свёрнут", r.stdout + r.stderr)  # the UI may no longer promise a taskbar entry
        try:
            c = {}
            for _ in range(60):
                c = self.state().get("conductor") or {}
                if c.get("pid") and self.nt_alive(c["pid"]):
                    break
                time.sleep(0.25)
            self.assertTrue(c.get("pid") and self.nt_alive(c["pid"]),
                            f"conductor did not start: {self.state()}")
            self.assertEqual(self.main_window(c["pid"]), "0",
                             f"conductor pid {c['pid']} owns a visible window")
            code, text = self.panel_status(PWSH)
            self.assertEqual(code, 0, text)
            self.assertIn("Сторож: работает", text)
        finally:
            subprocess.run([PWSH, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(panel),
                            "-Stop"], capture_output=True, text=True, env=env, timeout=60)
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline and self.nt_alive(c["pid"]):
            time.sleep(0.2)
        self.assertFalse(self.nt_alive(c["pid"]), "-Stop did not stop the conductor")

    def test_autostart_registration_runs_hidden_not_minimized(self):
        """A-01/A-04: the registered Task Scheduler action must carry `-WindowStyle Hidden` (a
        minimized console still takes a taskbar slot); register/unregister roundtrip on the
        fixture's own task name."""
        panel = self.flow / "tools" / "conductor-panel.ps1"
        r = subprocess.run([PWSH, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(panel),
                            "-Register"], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=60)
        if r.returncode:
            self.skipTest(f"Task Scheduler registration unavailable here: {(r.stdout + r.stderr).strip()}")
        try:
            q = subprocess.run(["powershell", "-NoProfile", "-Command",
                                "(Get-ScheduledTask -TaskPath '\\AgentFlow\\' | Where-Object "
                                f"{{ $_.Actions[0].Arguments -like '*{self.root}*' }})"
                                ".Actions[0].Arguments"],
                               capture_output=True, text=True, timeout=30)
            self.assertEqual(q.returncode, 0, q.stdout + q.stderr)
            self.assertIn("-WindowStyle Hidden", q.stdout)
            self.assertNotIn("Minimized", q.stdout)
        finally:
            subprocess.run([PWSH, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(panel),
                            "-Unregister"], capture_output=True, text=True, timeout=60)

    def test_launch_boundaries_carry_creation_controls(self):
        """A-02 static guard: the spawn boundaries hold real process-creation controls, not just
        quiet flags - a console created hidden for the session and the conductor starts, and the
        session moves stdin to an EOF'd pipe so no tool prompt can hang it."""
        src = (FLOW / "tools" / "conductor.ps1").read_text(encoding="utf-8")
        spawn = src[src.index("function Start-Orchestrator"):src.index("# --- one conductor per project")]
        self.assertIn("-WindowStyle Hidden", spawn)
        self.assertNotIn("Minimized", spawn)
        session = src[src.index("if ($Orchestrate) {"):src.index("function Start-Orchestrator")]
        self.assertIn("SetStdHandle(-10", session)             # stdin is moved, not merely unread
        self.assertIn("[IO.HandleInheritability]::Inheritable", session)  # the EOF pipe must reach the tools
        panel = (FLOW / "tools" / "conductor-panel.ps1").read_text(encoding="utf-8-sig")
        self.assertNotIn("WindowStyle Minimized", panel)
        self.assertIn("-WindowStyle Hidden", panel)

    def test_dry_run_only_says_what_it_would_do(self):
        self.report(needs=[NEED])
        out = self.conduct("-DryRun")
        self.assertIn("would start a background Orchestrator on codex", out)
        self.assertEqual(self.state(), {})
        self.assertIn("run --json --dry-run", self.calls())

    def test_dry_run_creates_no_runtime_and_keeps_the_completion_unreported(self):
        """A-02: a look changes nothing on disk - no .runtime directory appears, and a finished
        session's completion stays unreported so the next real tick sends the notice for real."""
        shutil.rmtree(self.rt)
        self.conduct("-DryRun")
        self.assertFalse(self.rt.exists(), "a dry run materialized tasks/.runtime")
        # an unreported finished session: the dry run prints the notice but must not consume it
        self.rt.mkdir(parents=True)
        st = {"sessions": 1,
              "session": {"n": 1, "tool": "codex", "startedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                          "finishedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                          "limitHit": False, "exitCode": 0, "pid": None}}
        state_file = self.rt / "conductor.json"
        state_file.write_text(json.dumps(st), encoding="utf-8")
        before = state_file.read_bytes()
        out = self.conduct("-DryRun")
        self.assertIn("Background Orchestrator (codex) finished", out)
        self.assertEqual(state_file.read_bytes(), before, "a dry run wrote conductor.json")
        self.assertNotIn("reportedFinish", self.state())
        # the next real tick reports it and records the fact
        out = self.conduct()
        self.assertIn("Background Orchestrator (codex) finished", out)
        self.assertEqual(self.state()["reportedFinish"], 1)

    def test_background_prompt_names_the_actual_installed_paths(self):
        """A-01: the session prompt points the Orchestrator at the layout actually installed here
        (canonical .agentsflower), not a hardcoded legacy name."""
        self.report(needs=[NEED])
        self.conduct()
        s = self.wait_finished(1)
        log = Path(s["log"]).read_text(encoding="utf-8", errors="replace")
        self.assertIn(f"{FLOW_NAME}/roles/orchestrator.md", log)
        self.assertIn(f"{FLOW_NAME}/docs/ai-handoff-protocol.md", log)
        self.assertIn(f"{FLOW_NAME}/tasks/.runtime/tick.json", log)
        self.assertNotIn(".agentflow/", log)

    def test_legacy_agentflow_install_prompts_its_own_paths(self):
        """A legacy .agentflow installation is migrated in place, not renamed: its background session is
        pointed at the .agentflow files it actually holds."""
        shutil.rmtree(self.flow)
        self.make_fixture(".agentflow")
        self.report(needs=[NEED])
        self.conduct()
        s = self.wait_finished(1)
        log = Path(s["log"]).read_text(encoding="utf-8", errors="replace")
        self.assertIn(".agentflow/roles/orchestrator.md", log)
        self.assertIn(".agentflow/docs/ai-handoff-protocol.md", log)
        self.assertNotIn(".agentsflower/", log)

    def test_logon_task_points_at_the_installed_script_and_disabled_shows(self):
        """A-01: the registered action's -File target exists and is this fixture's conductor.ps1;
        a disabled scheduled task is reported as disabled, never as enabled."""
        panel = self.flow / "tools" / "conductor-panel.ps1"
        r = subprocess.run([PWSH, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(panel),
                            "-Register"], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=60)
        if r.returncode:
            self.skipTest(f"Task Scheduler registration unavailable here: {(r.stdout + r.stderr).strip()}")
        try:
            q = subprocess.run(["powershell", "-NoProfile", "-Command",
                                "$t = Get-ScheduledTask -TaskPath '\\AgentFlow\\' | Where-Object "
                                f"{{ $_.Actions[0].Arguments -like '*{self.root}*' }}; "
                                "if (-not $t) { exit 3 }; $t = $t | Select-Object -First 1; "
                                "$t.TaskName; $t.State; $t.Actions[0].Arguments"],
                               capture_output=True, text=True, timeout=30)
            self.assertEqual(q.returncode, 0, q.stdout + q.stderr)
            lines = q.stdout.strip().splitlines()
            self.assertEqual(len(lines), 3, q.stdout)
            task_name, state, args = lines
            m = re.search(r'-File\s+"([^"]+)"', args)
            self.assertTrue(m, f"no -File target in the action: {args}")
            self.assertTrue(Path(m.group(1)).is_file(), f"registered script missing: {m.group(1)}")
            self.assertEqual(Path(m.group(1)).resolve(),
                             (self.flow / "tools" / "conductor.ps1").resolve())
            code, text = self.panel_status(PWSH)
            self.assertIn("Автозапуск при входе: включён", text)
            # disable the fixture's own task (never a pre-existing one) and check the row again
            d = subprocess.run(["powershell", "-NoProfile", "-Command",
                                f"Disable-ScheduledTask -TaskPath '\\AgentFlow\\' -TaskName '{task_name}'"],
                               capture_output=True, text=True, timeout=30)
            self.assertEqual(d.returncode, 0, d.stdout + d.stderr)
            code, text = self.panel_status(PWSH)
            self.assertIn("Автозапуск при входе: выключен (Disabled)", text)
        finally:
            subprocess.run([PWSH, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(panel),
                            "-Unregister"], capture_output=True, text=True, timeout=60)

    def test_a_live_orchestrator_is_left_alone(self):
        self.report(needs=[NEED], live={"holder": "claude", "at": "2026-10-08T12:00:00Z"})
        out = self.conduct()
        self.assertIn("claude is live", out)
        self.assertNotIn("session", self.state())

    def test_nothing_to_judge_starts_nothing(self):
        self.report()
        self.conduct()
        self.assertNotIn("session", self.state())

    def test_busy_machine_slot_waits_and_retries_after_release(self):
        self.report(needs=[NEED])
        env = {k: v for k, v in os.environ.items() if not k.startswith("AGENTFLOW_")}
        env["AGENTFLOW_MACHINE_STATE_DIR"] = str(self.root / "machine")
        helper = FLOW / "tools" / "machine_capacity.py"
        claim = subprocess.run([sys.executable, str(helper), "claim", "codex", str(self.root), "other-project",
                                "--pid", str(os.getpid())], capture_output=True, text=True, env=env, check=True)
        token = claim.stdout.strip()
        try:
            out = self.conduct()
            self.assertIn("waiting for shared machine capacity", out)
            self.assertNotIn("session", self.state())
            self.assertFalse(self.state().get("needsKey"))
        finally:
            subprocess.run([sys.executable, str(helper), "release", token], env=env, check=True)
        self.conduct()
        self.assertEqual(self.wait_finished(1)["tool"], "codex")

    def test_hand_over_then_next_tool_after_a_usage_limit(self):
        self.report(needs=[NEED])
        self.conduct()
        s = self.wait_finished(1)
        self.assertEqual(s["tool"], "codex")
        self.assertTrue(s["limitHit"])
        log = Path(s["log"]).read_text(encoding="utf-8", errors="replace")
        self.assertIn("exec", log)
        self.assertIn("--sandbox danger-full-access", log)
        self.assertIn("holder name 'codex-background'", log)
        self.assertIn("Autonomous orchestration", log)
        calls = self.calls()
        self.assertTrue(any(c.startswith("limit codex") for c in calls), calls)
        self.assertIn("release --holder codex-background", calls)

        out = self.conduct(next_tool="devin")  # same needs, but the last session hit a limit: hand over at once
        self.assertIn("Background Orchestrator (codex) finished", out)
        s = self.wait_finished(2)
        self.assertEqual(s["tool"], "devin")
        self.assertIn("--permission-mode dangerous", Path(s["log"]).read_text(encoding="utf-8", errors="replace"))

    def test_disabled_subscription_access_hands_over_to_the_next_tool(self):
        self.report(needs=[NEED])
        self.conduct(next_tool="claude")
        s = self.wait_finished(1)
        self.assertEqual(s["tool"], "claude")
        self.assertTrue(s["limitHit"])
        self.assertIn("disabled Claude subscription access",
                      Path(s["log"]).read_text(encoding="utf-8", errors="replace"))
        calls = self.calls()
        self.assertTrue(any(c.startswith("limit claude") for c in calls), calls)

        out = self.conduct(next_tool="codex")
        self.assertIn("Background Orchestrator (claude) finished", out)
        s = self.wait_finished(2)
        self.assertEqual(s["tool"], "codex")

    def test_same_needs_wait_for_the_cooldown(self):
        self.report(needs=[NEED])
        st = {"sessions": 1, "needsKey": None, "reportedFinish": 1,
              "session": {"n": 1, "tool": "codex", "startedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                          "finishedAt": "x", "limitHit": False, "pid": None}}
        (self.rt / "conductor.json").write_text(json.dumps(st), encoding="utf-8")
        out = self.conduct("-DryRun")
        self.assertIn("would start", out)  # other needs than last time: hand over
        # the key a real hand-over stores for these needs: the same needs must then wait
        key = hashlib.sha256(f"{NEED['task']}|{NEED['detail']}".encode()).hexdigest()[:16].upper()
        st["needsKey"] = key
        (self.rt / "conductor.json").write_text(json.dumps(st), encoding="utf-8")
        out = self.conduct("-DryRun")
        self.assertIn("same needs were handed over", out)

    def panel_status(self, shell):
        r = subprocess.run([shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                            str(self.flow / "tools" / "conductor-panel.ps1"), "-Status"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
        return r.returncode, r.stdout + r.stderr

    def test_one_conductor_per_project_and_the_panel_sees_it(self):
        self.report()
        self.assertEqual(self.panel_status(PWSH)[0], 1)
        env = {k: v for k, v in os.environ.items() if not k.startswith("AGENTFLOW_")}
        env["AGENTFLOW_PYTHON"] = sys.executable
        first = subprocess.Popen([PWSH, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                                  str(self.flow / "tools" / "conductor.ps1"), "-NoNotify",
                                  "-IntervalMinutes", "60"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)
        try:
            for _ in range(60):
                if (self.state().get("conductor") or {}).get("lastRound"):
                    break
                time.sleep(0.5)
            self.assertEqual(self.state()["conductor"]["pid"], first.pid)
            out = self.conduct()
            self.assertIn("already running", out)
            self.assertNotIn("need", out)
            for shell in filter(None, (PWSH, shutil.which("powershell"))):
                code, text = self.panel_status(shell)
                self.assertEqual(code, 0, text)
            self.assertIn("Сторож: работает", self.panel_status(PWSH)[1])
        finally:
            first.kill()
            first.wait()
        self.assertEqual(self.panel_status(PWSH)[0], 1)

    def test_environment_reaches_the_session_window_without_a_plaintext_file(self):
        """AGENTFLOW_* (a dummy secret) is handed over in memory: the child tool sees it, no runtime file
        serializes it, and a leftover conductor.env.json from an older version is removed (dummy secrets only)."""
        self.report(needs=[NEED])
        (self.root / "fake-codex.cmd").write_text(
            "@echo off\r\necho secret-echo:%AGENTFLOW_DUMMY_SECRET%\r\nexit /b 0\r\n", encoding="ascii")
        legacy = self.rt / "conductor.env.json"
        legacy.write_text('{"AGENTFLOW_OLD": "stale-plaintext"}', encoding="utf-8")
        self.conduct(env_extra={"AGENTFLOW_DUMMY_SECRET": "shh-dummy-secret"})
        s = self.wait_finished(1)
        log = Path(s["log"]).read_text(encoding="utf-8", errors="replace")
        self.assertIn("secret-echo:shh-dummy-secret", log)
        self.assertFalse(legacy.exists(), "plaintext env handover file still exists")
        for p in self.rt.iterdir():
            if p.is_file() and p.name != Path(s["log"]).name:
                self.assertNotIn(b"shh-dummy-secret", p.read_bytes(), p.name)

    def test_all_tools_limited_starts_nothing(self):
        self.report(needs=[NEED])
        out = self.conduct(next_tool="")
        self.assertIn("all tools limited", out)
        self.assertNotIn("session", self.state())


if __name__ == "__main__":
    unittest.main()
