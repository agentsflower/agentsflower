"""run_task.py lifecycle in disposable repositories: Python fake workers, isolated machine state, no real model calls."""
import json
import os
import shutil
import subprocess
import sys
import time
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_endcheck  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402

FLOW = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(FLOW / "tools"))
import gate  # noqa: E402
import run_task  # noqa: E402


def fake_tool(tmp, name, body_cmd, body_sh):
    """A fake worker CLI: .cmd on Windows, executable .sh elsewhere."""
    if os.name == "nt":
        p = Path(tmp) / f"{name}.cmd"
        p.write_text("@echo off\r\n" + body_cmd + "\r\n", encoding="ascii")
        return p
    p = Path(tmp) / f"{name}.sh"
    p.write_text("#!/bin/sh\n" + body_sh + "\n", encoding="ascii")
    p.chmod(0o755)
    return p


class ModelProbeArgvTests(unittest.TestCase):
    def test_bootstrap_probe_argv_and_denial(self):
        expected = {
            "devin": ["-p", "reply with the single word ok", "--respect-workspace-trust", "false",
                      "--permission-mode", "auto", "--model", "test-model"],
            "codex": ["exec", "--sandbox", "read-only", "--skip-git-repo-check",
                      "reply with the single word ok", "-m", "test-model"],
            "claude": ["-p", "reply with the single word ok", "--allowedTools", "", "--model", "test-model"],
            "agy": ["-p", "reply with the single word ok", "--output-format", "stream-json",
                    "--model", "test-model"],
        }
        for tool, argv in expected.items():
            for denied in (False, True):
                with self.subTest(tool=tool, denied=denied):
                    calls = []

                    def fake_capture(args, timeout, cwd=None):
                        calls.append(args)
                        if cwd is None:
                            self.assertEqual(args[1:], run_task.PROBE_ARGS[tool])
                            return 0, "authenticated"
                        self.assertEqual(list(Path(cwd).iterdir()), [])
                        self.assertEqual(args, ["fake-cli"] + argv)
                        self.assertEqual(timeout, 17)
                        return (4 if denied else 0), "ok; never serialize probe output"

                    with patch.dict(os.environ, {f"AGENTFLOW_{tool.upper()}_MODEL_PROBE": "on",
                                                 "AGENTFLOW_MODEL_PROBE_TIMEOUT": "17"}, clear=True), \
                            patch.object(run_task, "tool_exe", return_value="fake-cli"), \
                            patch.object(run_task.shutil, "which", return_value="fake-cli"), \
                            patch.object(run_task, "limit_until", return_value=None), \
                            patch.object(run_task, "run_capture", side_effect=fake_capture):
                        if denied:
                            with self.assertRaisesRegex(run_task.LaunchError, "was denied.*exit 4"):
                                run_task.resource_check(tool, "test-model")
                        else:
                            evidence = run_task.resource_check(tool, "test-model")["modelProbe"]
                            self.assertEqual(evidence["argv"], argv)
                            self.assertEqual(evidence["model"], "test-model")
                            self.assertEqual(evidence["source"], "builtin")
                            self.assertEqual(evidence["result"], "ok")
                            self.assertTrue(evidence["at"])
                            self.assertNotIn("never serialize", str(evidence))
                    self.assertEqual(len(calls), 2)

    def test_model_probe_carries_the_worker_effort(self):
        """The model probe asks the same concrete identity the worker would run: task effort rides the
        tool's own flag (codex -c model_reasoning_effort=, claude/agy --effort; devin has no flag - its
        model name is the tier)."""
        tails = {"codex": ["-c", "model_reasoning_effort=xhigh"],
                 "claude": ["--effort", "xhigh"],
                 "agy": ["--effort", "xhigh"]}
        for tool, tail in tails.items():
            with self.subTest(tool=tool):
                calls = []

                def fake_capture(args, timeout, cwd=None):
                    calls.append(args)
                    return 0, "ok"

                with patch.dict(os.environ, {f"AGENTFLOW_{tool.upper()}_MODEL_PROBE": "on"}, clear=True), \
                        patch.object(run_task, "tool_exe", return_value="fake-cli"), \
                        patch.object(run_task.shutil, "which", return_value="fake-cli"), \
                        patch.object(run_task, "limit_until", return_value=None), \
                        patch.object(run_task, "run_capture", side_effect=fake_capture):
                    evidence = run_task.resource_check(tool, "test-model", "xhigh")["modelProbe"]
                probe_argv = calls[1]
                self.assertEqual(probe_argv[-len(tail):], tail)
                self.assertEqual(evidence["argv"][-len(tail):], tail)
                self.assertEqual((evidence["model"], evidence["effort"]), ("test-model", "xhigh"))

    def test_model_probe_effort_comes_from_env_args_when_the_task_sets_none(self):
        """AGENTFLOW_<TOOL>_ARGS is part of the worker identity: its effort flag feeds the probe the same
        way the task's own effort= does."""
        calls = []

        def fake_capture(args, timeout, cwd=None):
            calls.append(args)
            return 0, "ok"

        with patch.dict(os.environ, {"AGENTFLOW_CLAUDE_MODEL_PROBE": "on",
                                     "AGENTFLOW_CLAUDE_ARGS": "--effort high --model m-env"}, clear=True), \
                patch.object(run_task, "tool_exe", return_value="fake-cli"), \
                patch.object(run_task.shutil, "which", return_value="fake-cli"), \
                patch.object(run_task, "limit_until", return_value=None), \
                patch.object(run_task, "run_capture", side_effect=fake_capture):
            evidence = run_task.resource_check("claude", None, None)["modelProbe"]
        self.assertEqual(calls[1][-4:], ["--model", "m-env", "--effort", "high"])
        self.assertEqual((evidence["model"], evidence["effort"]), ("m-env", "high"))

    def test_probes_execute_the_workers_own_env_args(self):
        """T-253 P-01/P-03: a non-default launch config is what both probes execute - the identical
        AGENTFLOW_<TOOL>_ARGS slice the worker argv embeds (account/profile config; the task's Model
        line already wins inside env_args), the model probe adding the resolved model flags. Secret-
        bearing env tokens reach only the spawned argv: evidence and refusals keep <env arg>
        placeholders and a hash, never the tokens."""
        secret = "DUMMY-TOKEN-VALUE-0123456789abcdef"
        env = {"AGENTFLOW_DEVIN_MODEL_PROBE": "on",
               "AGENTFLOW_DEVIN_ARGS": f'--profile ops --token {secret} --model m-env'}
        eargs = ["--profile", "ops", "--token", secret]    # the env --model loses to the task's Model
        calls = []

        def fake_capture(args, timeout, cwd=None):
            calls.append(args)
            return 0, "ok"

        with patch.dict(os.environ, env, clear=True), \
                patch.object(run_task, "tool_exe", return_value="fake-cli"), \
                patch.object(run_task.shutil, "which", return_value="fake-cli"), \
                patch.object(run_task, "limit_until", return_value=None), \
                patch.object(run_task, "run_capture", side_effect=fake_capture):
            check = run_task.resource_check("devin", "task-model")
            worker = run_task.tool_argv("devin", "developer", "<prompt>", "task-model", None)
        tail = eargs + ["--model", "task-model"]
        self.assertEqual(calls[0], ["fake-cli", "auth", "status"] + eargs)
        self.assertEqual(calls[1], ["fake-cli"] + run_task.MODEL_PROBE_ARGS["devin"] + tail)
        self.assertEqual(worker[-len(tail):], tail)        # the identical tail the worker launches with
        mask = ["<env arg>"] * len(eargs)
        self.assertEqual(check["probe"], run_task.PROBE_ARGS["devin"] + mask)
        self.assertEqual(check["envArgsHash"], run_task.argv_hash(eargs))
        self.assertEqual(check["modelProbe"]["argv"],
                         run_task.MODEL_PROBE_ARGS["devin"] + mask + ["--model", "task-model"])
        self.assertNotIn(secret, str(check))
        self.assertNotIn("m-env", str(check))

        def deny(args, timeout, cwd=None):
            return (0, "ok") if cwd is None else (4, "denied")

        with patch.dict(os.environ, env, clear=True), \
                patch.object(run_task, "tool_exe", return_value="fake-cli"), \
                patch.object(run_task.shutil, "which", return_value="fake-cli"), \
                patch.object(run_task, "limit_until", return_value=None), \
                patch.object(run_task, "run_capture", side_effect=deny):
            with self.assertRaises(run_task.LaunchError) as e:
                run_task.resource_check("devin", "task-model")
        self.assertIn("<env arg>", str(e.exception))
        self.assertNotIn(secret, str(e.exception))
        self.assertNotIn("ops", str(e.exception))

    def test_probes_execute_env_args_identity_without_a_task_model(self):
        """T-253 P-01/P-04, second parity case: with no task Model line the env args carry the whole
        launch identity - both probes embed the identical env-args slice the worker argv ends with,
        and the model probe re-declares the resolved model and effort the worker effectively gets."""
        env = {"AGENTFLOW_CLAUDE_MODEL_PROBE": "on",
               "AGENTFLOW_CLAUDE_ARGS": "--profile work --effort high --model m-env"}
        eargs = ["--profile", "work", "--effort", "high", "--model", "m-env"]
        calls = []

        def fake_capture(args, timeout, cwd=None):
            calls.append(args)
            return 0, "ok"

        with patch.dict(os.environ, env, clear=True), \
                patch.object(run_task, "tool_exe", return_value="fake-cli"), \
                patch.object(run_task.shutil, "which", return_value="fake-cli"), \
                patch.object(run_task, "limit_until", return_value=None), \
                patch.object(run_task, "run_capture", side_effect=fake_capture):
            check = run_task.resource_check("claude", None, None)
            worker = run_task.tool_argv("claude", "developer", "<prompt>", None, None)
        self.assertEqual(calls[0], ["fake-cli", "auth", "status"] + eargs)
        mp = calls[1][1:]
        base = run_task.MODEL_PROBE_ARGS["claude"]
        self.assertEqual(mp[:len(base)], base)
        self.assertEqual(mp[len(base):-4], eargs)                       # env-args slice, verbatim
        self.assertEqual(mp[-4:], ["--model", "m-env", "--effort", "high"])  # the resolved identity
        self.assertEqual(worker[-len(eargs):], eargs)                   # identical to the worker's slice
        self.assertEqual((check["model"], check["effort"]), ("m-env", "high"))

    def test_an_error_payload_at_exit_zero_fails_both_probes(self):
        """A CLI that exits 0 while reporting an error payload proves neither account access nor model
        inference; the payload's contents stay out of diagnostics and evidence."""
        shapes = ('{"error": {"message": "unauthorized", "token": "SECRET-VALUE"}}',
                  '{"type": "result", "is_error": true, "secret": "SECRET-VALUE"}',
                  'noise\n{"type": "error", "error": "SECRET-VALUE"}\nmore noise')
        for payload in shapes:
            for which in ("account", "model"):
                with self.subTest(payload=payload[:30], which=which):
                    calls = []

                    def fake_capture(args, timeout, cwd=None):
                        calls.append(args)
                        if which == "model" and cwd is not None:
                            return 0, payload
                        if which == "account" and cwd is None:
                            return 0, payload
                        return 0, "ok"

                    with patch.dict(os.environ, {"AGENTFLOW_DEVIN_MODEL_PROBE": "on"}, clear=True), \
                            patch.object(run_task, "tool_exe", return_value="fake-cli"), \
                            patch.object(run_task.shutil, "which", return_value="fake-cli"), \
                            patch.object(run_task, "limit_until", return_value=None), \
                            patch.object(run_task, "run_capture", side_effect=fake_capture):
                        with self.assertRaises(run_task.LaunchError) as e:
                            run_task.resource_check("devin", "test-model")
                    self.assertEqual(e.exception.kind, "denied")
                    self.assertIn("error payload", str(e.exception))
                    self.assertIn("exit 0", str(e.exception))
                    self.assertNotIn("SECRET-VALUE", str(e.exception))

    def test_probe_payload_error_shapes(self):
        self.assertEqual(run_task.probe_payload_error('{"error": "denied"}'), "error")
        self.assertEqual(run_task.probe_payload_error('{"is_error": true}'), "is_error")
        self.assertEqual(run_task.probe_payload_error('{"type": "error"}'), "type=error")
        self.assertEqual(run_task.probe_payload_error('{"status": "error"}'), "status=error")
        self.assertEqual(run_task.probe_payload_error('[{"ok": 1}, {"error": "x"}]'), "error")
        self.assertIsNone(run_task.probe_payload_error("ok"))
        self.assertIsNone(run_task.probe_payload_error('{"error": null, "loggedIn": true}'))
        self.assertIsNone(run_task.probe_payload_error('{"type": "result", "is_error": false}'))

    def test_probe_answer_missing_shapes(self):
        p = run_task.MODEL_PROBE_PROMPT
        self.assertEqual(run_task.probe_answer_missing("", p), "empty")
        self.assertEqual(run_task.probe_answer_missing("   \n", p), "empty")
        self.assertEqual(run_task.probe_answer_missing(p, p), "echo")
        self.assertEqual(run_task.probe_answer_missing(f'run: devin -p "{p}" --permission-mode auto', p),
                         "no-answer")
        self.assertEqual(run_task.probe_answer_missing("the status is broken", p), "no-answer")
        self.assertEqual(run_task.probe_answer_missing(
            "Usage: devin [OPTIONS] COMMAND [ARGS]...\n  --help  Show this message and exit.", p), "help")
        self.assertIsNone(run_task.probe_answer_missing("ok", p))
        self.assertIsNone(run_task.probe_answer_missing("OK.", p))
        self.assertIsNone(run_task.probe_answer_missing("assistant: Okay", p))
        self.assertIsNone(run_task.probe_answer_missing(f"user: {p}\nassistant: ok", p))

    def test_model_probe_needs_a_positive_answer_not_a_clean_exit(self):
        """T-249: a clean exit is not inference evidence - empty output, a mirrored prompt, or
        usage/help text refuse the launch; only output carrying the requested answer records ok.
        The older failure classes (nonzero exit, error payload) classify exactly as before."""
        rejects = {"empty": "",
                   "echo": run_task.MODEL_PROBE_PROMPT,
                   "echo-argv": f'-p "{run_task.MODEL_PROBE_PROMPT}" '
                                "--respect-workspace-trust false --permission-mode auto",
                   "help": "Usage: devin [OPTIONS] COMMAND [ARGS]...\n"
                           "  --help  Show this message and exit.",
                   "noise": "devin CLI 9.9.9 session started\n"}
        accepts = ("ok", "OK.\n",
                   '{"type": "result", "result": "ok"}',
                   f"user: {run_task.MODEL_PROBE_PROMPT}\nassistant: ok")
        for shape, out in rejects.items():
            with self.subTest(shape=shape):
                def fake_capture(args, timeout, cwd=None):
                    return (0, "authenticated") if cwd is None else (0, out)
                with patch.dict(os.environ, {"AGENTFLOW_DEVIN_MODEL_PROBE": "on"}, clear=True), \
                        patch.object(run_task, "tool_exe", return_value="fake-cli"), \
                        patch.object(run_task.shutil, "which", return_value="fake-cli"), \
                        patch.object(run_task, "limit_until", return_value=None), \
                        patch.object(run_task, "run_capture", side_effect=fake_capture):
                    with self.assertRaises(run_task.LaunchError) as e:
                        run_task.resource_check("devin", "test-model")
                self.assertEqual(e.exception.kind, "denied")
                self.assertIn("no positive answer", str(e.exception))
        for out in accepts:
            with self.subTest(out=out[:40]):
                def fake_capture(args, timeout, cwd=None):
                    return (0, "authenticated") if cwd is None else (0, out)
                with patch.dict(os.environ, {"AGENTFLOW_DEVIN_MODEL_PROBE": "on"}, clear=True), \
                        patch.object(run_task, "tool_exe", return_value="fake-cli"), \
                        patch.object(run_task.shutil, "which", return_value="fake-cli"), \
                        patch.object(run_task, "limit_until", return_value=None), \
                        patch.object(run_task, "run_capture", side_effect=fake_capture):
                    evidence = run_task.resource_check("devin", "test-model")["modelProbe"]
                self.assertEqual(evidence["result"], "ok")
        for code, out in ((3, "denied"), (0, '{"error": "quota"}')):
            with self.subTest(code=code, out=out):
                def fake_capture(args, timeout, cwd=None):
                    return (0, "authenticated") if cwd is None else (code, out)
                with patch.dict(os.environ, {"AGENTFLOW_DEVIN_MODEL_PROBE": "on"}, clear=True), \
                        patch.object(run_task, "tool_exe", return_value="fake-cli"), \
                        patch.object(run_task.shutil, "which", return_value="fake-cli"), \
                        patch.object(run_task, "limit_until", return_value=None), \
                        patch.object(run_task, "run_capture", side_effect=fake_capture):
                    with self.assertRaises(run_task.LaunchError) as e:
                        run_task.resource_check("devin", "test-model")
                self.assertEqual(e.exception.kind, "denied")
                self.assertNotIn("no positive answer", str(e.exception))

    def test_account_probe_needs_positive_evidence_not_a_clean_exit(self):
        """T-249 E-05: the account probe obeys the same positive-evidence rule - a silent,
        self-echoing or help-text exit 0 is not access, for the built-in argv and an operator
        override alike. The probe asks for no particular word, so any substantive output counts;
        a nonzero exit or an error payload still classify exactly as before."""
        usage = "Usage: devin [OPTIONS] COMMAND [ARGS]...\n  --help  Show this message and exit."
        cases = [({"AGENTFLOW_DEVIN_MODEL_PROBE": "on"},
                  {"empty": "", "echo": "auth status", "help": usage}),
                 ({"AGENTFLOW_DEVIN_PROBE": "--check", "AGENTFLOW_DEVIN_MODEL_PROBE": "on"},
                  {"empty": "", "echo": "--check", "help": usage})]
        for env, rejects in cases:
            for shape, out in rejects.items():
                with self.subTest(shape=shape, env=env):
                    def fake_capture(args, timeout, cwd=None):
                        return 0, out
                    with patch.dict(os.environ, env, clear=True), \
                            patch.object(run_task, "tool_exe", return_value="fake-cli"), \
                            patch.object(run_task.shutil, "which", return_value="fake-cli"), \
                            patch.object(run_task, "limit_until", return_value=None), \
                            patch.object(run_task, "run_capture", side_effect=fake_capture):
                        with self.assertRaises(run_task.LaunchError) as e:
                            run_task.resource_check("devin", "test-model")
                    self.assertEqual(e.exception.kind, "denied")
                    self.assertIn("no positive evidence", str(e.exception))
                    self.assertNotIn("--check", str(e.exception))  # operator argv stays out of diagnostics
        for out in ("authenticated", "Logged in (via Devin).\nUser: tester"):
            with self.subTest(out=out[:30]):
                def fake_capture(args, timeout, cwd=None):
                    return (0, out) if cwd is None else (0, "ok")
                with patch.dict(os.environ, {"AGENTFLOW_DEVIN_MODEL_PROBE": "on"}, clear=True), \
                        patch.object(run_task, "tool_exe", return_value="fake-cli"), \
                        patch.object(run_task.shutil, "which", return_value="fake-cli"), \
                        patch.object(run_task, "limit_until", return_value=None), \
                        patch.object(run_task, "run_capture", side_effect=fake_capture):
                    evidence = run_task.resource_check("devin", "test-model")["modelProbe"]
                self.assertEqual(evidence["result"], "ok")
        for code, out in ((3, "denied"), (0, '{"error": "quota"}')):
            with self.subTest(code=code):
                def fake_capture(args, timeout, cwd=None):
                    return (code, out) if cwd is None else (0, "ok")
                with patch.dict(os.environ, {"AGENTFLOW_DEVIN_MODEL_PROBE": "on"}, clear=True), \
                        patch.object(run_task, "tool_exe", return_value="fake-cli"), \
                        patch.object(run_task.shutil, "which", return_value="fake-cli"), \
                        patch.object(run_task, "limit_until", return_value=None), \
                        patch.object(run_task, "run_capture", side_effect=fake_capture):
                    with self.assertRaises(run_task.LaunchError) as e:
                        run_task.resource_check("devin", "test-model")
                self.assertEqual(e.exception.kind, "denied")
                self.assertNotIn("no positive evidence", str(e.exception))

    def test_resource_check_kinds(self):
        """The scheduler's actionable classes: missing executable, hold, denial and unverifiable backend
        are distinct kinds; capacity waits come from the lease claim, not this check."""
        with patch.object(run_task, "tool_exe", return_value="definitely-missing-cli"), \
                patch.object(run_task.shutil, "which", return_value=None), \
                patch.object(run_task.Path, "exists", return_value=False):
            with self.assertRaises(run_task.LaunchError) as e:
                run_task.resource_check("devin", "m")
            self.assertEqual(e.exception.kind, "unavailable")
        later = datetime.now(timezone.utc) + timedelta(hours=2)
        with patch.object(run_task, "tool_exe", return_value="fake-cli"), \
                patch.object(run_task.shutil, "which", return_value="fake-cli"), \
                patch.object(run_task, "limit_until", return_value=later):
            with self.assertRaises(run_task.LaunchError) as e:
                run_task.resource_check("devin", "m")
            self.assertEqual(e.exception.kind, "hold")
        with patch.dict(os.environ, {"AGENTFLOW_DEVIN_PROBE": "off"}, clear=True), \
                patch.object(run_task, "tool_exe", return_value="fake-cli"), \
                patch.object(run_task.shutil, "which", return_value="fake-cli"), \
                patch.object(run_task, "limit_until", return_value=None):
            with self.assertRaises(run_task.LaunchError) as e:
                run_task.resource_check("devin", "m")
            self.assertEqual(e.exception.kind, "unavailable")

    def test_builtin_probes_match_installed_cli_help_without_escalation(self):
        """Reviewed against installed --help (T-022): every built-in names the flag its CLI needs for
        noninteractive inference in an empty untrusted temporary directory, and none escalates permissions."""
        codex = run_task.MODEL_PROBE_ARGS["codex"]
        self.assertIn("--skip-git-repo-check", codex)   # codex exec refuses outside a repository
        self.assertEqual(codex[codex.index("--sandbox") + 1], "read-only")
        devin = run_task.MODEL_PROBE_ARGS["devin"]
        self.assertEqual(devin[devin.index("--respect-workspace-trust") + 1], "false")  # print mode fails untrusted
        self.assertEqual(devin[devin.index("--permission-mode") + 1], "auto")           # read-only approval only
        claude = run_task.MODEL_PROBE_ARGS["claude"]
        self.assertIn("-p", claude)                     # print mode: the workspace trust dialog is skipped
        self.assertEqual(claude[claude.index("--allowedTools") + 1], "")                # no tools at all
        self.assertEqual(run_task.MODEL_PROBE_ARGS["agy"], ["-p", "reply with the single word ok",
                                                          "--output-format", "stream-json"])
        for argv in run_task.MODEL_PROBE_ARGS.values():
            for forbidden in ("--dangerously-skip-permissions", "danger-full-access", "dangerous"):
                self.assertNotIn(forbidden, argv)  # devin's "--permission-mode auto" is asserted above


class RunTaskTests(unittest.TestCase):
    def setUp(self):
        test_endcheck.WorktreeCopyTests.setUp(self)  # temp repo root "p" + worktree self.wt on t-001-probe
        self.flow = self.root / ".agentflow"
        shutil.copy(FLOW / "tasks/_template.md", self.flow / "tasks")
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("AGENTFLOW_")}
        self.env.update(AGENTFLOW_PYTHON=sys.executable, PYTHONUTF8="1",
                        AGENTFLOW_MACHINE_STATE_DIR=str(Path(self.tmp.name) / "machine"),
                        AGENTFLOW_DEVIN_MODEL_PROBE="on")  # opt into the built-in audited inference probe
        self.env["PATH"] = str(Path(sys.executable).parent) + os.pathsep + self.env["PATH"]
        self.env.update(GIT_AUTHOR_NAME="test", GIT_AUTHOR_EMAIL="test@example.invalid",
                        GIT_COMMITTER_NAME="test", GIT_COMMITTER_EMAIL="test@example.invalid")
        self.tool("ledger.py", "add", "T-001", "--title", "Probe", "--stage", "1",
                  "--role", "developer", "--tool", "devin", "--status", "ready")
        self.rt_file = self.flow / "tasks" / ".runtime" / "T-001.json"

    def tearDown(self):
        for _ in range(10):  # a just-finished worker may still hold the temp tree for a moment
            try:
                test_endcheck.WorktreeCopyTests.tearDown(self)
                return
            except OSError:
                time.sleep(0.5)

    def tool(self, name, *args):
        r = subprocess.run([sys.executable, str(self.flow / "tools" / name), *args],
                           cwd=self.root, env=self.env, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r

    def launch(self, *args, env=None, timeout=45):
        return subprocess.run([sys.executable, str(self.flow / "tools" / "run_task.py"), *args],
                              cwd=self.root, env={**self.env, **(env or {})},
                              capture_output=True, text=True, encoding="utf-8", errors="replace",
                              timeout=timeout)

    def attempt(self):
        return json.loads(self.rt_file.read_text(encoding="utf-8-sig"))["attempts"][-1]

    def wait_state(self, want, timeout=30):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            a = self.attempt()
            if a["status"] == want:
                return a
            time.sleep(0.2)
        self.fail(f"attempt did not reach '{want}': {self.attempt()}")

    def fake_devin(self, cmd, sh, probe="ok"):
        """A fake devin CLI; `probe` answers the built-in model check (argv[1] is its fixed prompt)."""
        pc = {"ok": 'if "%~2"=="reply with the single word ok" (echo ok & exit /b 0)\r\n',
              "deny": 'if "%~2"=="reply with the single word ok" exit /b 4\r\n'}.get(probe, "")
        ps = {"ok": 'if [ "$2" = "reply with the single word ok" ]; then echo ok; exit 0; fi\n',
              "deny": 'if [ "$2" = "reply with the single word ok" ]; then exit 4; fi\n'}.get(probe, "")
        self.env["AGENTFLOW_DEVIN"] = str(fake_tool(self.tmp.name, "fake-devin", pc + cmd, ps + sh))

    # --- manual cycle, duplicate and terminal refusals ---------------------------------------------------------
    def test_manual_cycle_duplicate_and_relaunch(self):
        r = self.launch("T-001", "--manual")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("in progress", self.tool("ledger.py", "show", "T-001").stdout)
        self.assertEqual(self.attempt()["status"], "running")
        r = self.launch("T-001", "--manual")  # one task = one worker
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("already has a running attempt", r.stdout + r.stderr)
        self.assertEqual(len(json.loads(self.rt_file.read_text())["attempts"]), 1)
        self.assertEqual(self.launch("T-001", "--mark-finished").returncode, 0)
        self.assertEqual(self.attempt()["status"], "exited")
        self.assertEqual(self.launch("T-001", "--manual").returncode, 0)
        self.assertEqual(len(json.loads(self.rt_file.read_text())["attempts"]), 2)

    def test_awaiting_approval_and_terminal_states_refuse(self):
        self.tool("ledger.py", "add", "T-002", "--title", "Plan", "--stage", "1",
                  "--role", "developer", "--tool", "devin")  # blocked, awaiting approval
        src = self.flow / "tasks" / "T-001-probe.md"
        (self.flow / "tasks" / "T-002-probe.md").write_text(
            src.read_text().replace("T-001", "T-002").replace("t-001-probe", "t-002-probe"), encoding="utf-8")
        r = self.launch("T-002", "--manual")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("awaits the human's approval", r.stdout + r.stderr)
        self.tool("ledger.py", "set", "T-001", "--status", "cancelled", "--notes", "probe")
        r = self.launch("T-001", "--manual")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("final ledger status", r.stdout + r.stderr)
        self.assertFalse(self.rt_file.exists())

    def test_launch_lock_blocks_and_stale_lock_is_removed(self):
        lock = self.flow / "tasks" / ".runtime" / "launch.lock"
        lock.parent.mkdir(exist_ok=True)
        lock.write_text("x")
        r = self.launch("T-001", "--manual")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("another launcher run is in progress", r.stdout + r.stderr)
        self.assertFalse(self.rt_file.exists())
        old = time.time() - 400  # left by a crashed launcher: older than five minutes
        os.utime(lock, (old, old))
        r = self.launch("T-001", "--manual")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_corrupted_runtime_state_fails_closed(self):
        self.rt_file.parent.mkdir(exist_ok=True)
        self.rt_file.write_text("{ not json", encoding="utf-8")
        r = self.launch("T-001", "--manual")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("runtime state", r.stdout + r.stderr)

    def test_structurally_invalid_runtime_state_fails_closed(self):
        """A file that parses but is not an attempt history also refuses the launch and shows up in
        --status: schema is checked at read time, never guessed as 'no active work'."""
        self.rt_file.parent.mkdir(exist_ok=True)
        cases = [
            {"taskId": "T-999", "attempts": []},                                 # another task's state
            {"attempts": []},                                                    # names no task at all
            {"taskId": "T-001"},                                                 # no attempts list
            {"taskId": "T-001", "attempts": {"n": 1}},                           # attempts not a list
            {"taskId": "T-001", "attempts": [{"n": "1", "status": "running"}]},  # n not an int
            {"taskId": "T-001", "attempts": [{"n": 1, "status": "bogus"}]},      # unknown status
            {"taskId": "T-001", "attempts": [{"n": 1, "status": "exited", "taskId": "T-999"}]},  # other task's attempt
            ["T-001"],                                                           # not an object
            {},                                                                  # empty container is not 'no attempts'
        ]
        for bad in cases:
            with self.subTest(bad=bad):
                self.rt_file.write_text(json.dumps(bad), encoding="utf-8")
                r = self.launch("T-001", "--manual")
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("runtime state", r.stdout + r.stderr)
                self.assertIn("state-error", self.launch("--status").stdout)

    def test_terminal_states_acquire_no_attempt(self):
        """done/rejected/cancelled cannot launch a new attempt; the legacy verify record that proves
        'done' (no taskId/headerHash fields) still counts - the migration path for old evidence."""
        src = (self.flow / "tasks" / "T-001-probe.md").read_text(encoding="utf-8")
        for tid in ("T-002", "T-003"):
            (self.flow / "tasks" / f"{tid}-probe.md").write_text(
                src.replace("T-001", tid).replace("t-001-probe", f"{tid.lower()}-probe"), encoding="utf-8")
            self.tool("ledger.py", "add", tid, "--title", "Probe", "--stage", "1",
                      "--role", "developer", "--tool", "devin", "--status", "ready")
        # the claim path: a recorded running attempt, then the terminal ledger transitions
        rt = self.flow / "tasks" / ".runtime"
        rt.mkdir(exist_ok=True)
        for tid in ("T-002", "T-003"):
            (rt / f"{tid}.json").write_text(json.dumps({"taskId": tid, "attempts": [{"n": 1, "status": "running"}]}),
                                           encoding="utf-8")
            self.tool("ledger.py", "set", tid, "--status", "in progress")
            state = json.loads((rt / f"{tid}.json").read_text(encoding="utf-8"))
            state["attempts"][-1]["status"] = "exited"  # the worker ended; the ledger decides next
            (rt / f"{tid}.json").write_text(json.dumps(state), encoding="utf-8")
        self.tool("ledger.py", "set", "T-002", "--status", "rejected", "--notes", "-> T-003: probe")
        # 'done' needs a passing verify: a pre-2.12.1 record without the binding fields stays valid
        self.tool("ledger.py", "set", "T-003", "--status", "review")
        (rt / "T-003.verify.json").write_text(json.dumps([{
            "n": 1, "at": "2026-10-17T00:00:00Z", "attempt": 1, "role": "developer",
            "sha": "abc1234", "target": "local", "ok": True, "problems": [], "checks": [], "log": None}]),
            encoding="utf-8")
        self.tool("ledger.py", "set", "T-003", "--status", "done", "--commit", "abc1234")
        for tid in ("T-002", "T-003"):
            r = self.launch(tid, "--manual")
            self.assertNotEqual(r.returncode, 0, tid)
            self.assertIn("final ledger status", r.stdout + r.stderr, tid)
            attempts = json.loads((rt / f"{tid}.json").read_text(encoding="utf-8"))["attempts"]
            self.assertEqual(len(attempts), 1)  # no new attempt was acquired

    def test_acceptance_is_bound_to_the_current_attempt_and_task_file(self):
        """`set --status done` takes only a PASS bound to this task, its last attempt, the current
        requirements hash and the artifact SHA. A stale PASS (earlier attempt, changed header) or a
        different artifact never accepts; a truthy non-boolean `ok` is a diagnosable error, not evidence."""
        rt_dir = self.rt_file.parent
        rt_dir.mkdir(exist_ok=True)
        sha = "a" * 40

        def task_file(tid):
            return (self.flow / "tasks" / f"{tid}-probe.md").read_text(encoding="utf-8")

        def rec(tid, hh, **kw):
            return {"n": 1, "at": "2026-10-17T00:00:00Z", "taskId": tid, "attempt": 1,
                    "role": "developer", "headerHash": hh, "sha": sha, "target": "local",
                    "ok": True, "problems": [], "checks": [], "log": None, **kw}

        def done(tid, commit=sha):
            return subprocess.run([sys.executable, str(self.flow / "tools" / "ledger.py"), "set",
                                   tid, "--status", "done", "--commit", commit],
                                  cwd=self.root, env=self.env, capture_output=True, text=True)

        # T-001: a fully bound PASS accepts
        self.rt_file.write_text(json.dumps({"taskId": "T-001", "attempts": [
            {"n": 1, "status": "running", "taskId": "T-001"}]}), encoding="utf-8")
        self.tool("ledger.py", "set", "T-001", "--status", "in progress")
        self.rt_file.write_text(json.dumps({"taskId": "T-001", "attempts": [
            {"n": 1, "status": "exited", "taskId": "T-001"}]}), encoding="utf-8")
        self.tool("ledger.py", "set", "T-001", "--status", "review")
        hh = gate.sha256(gate.header(task_file("T-001")))
        (rt_dir / "T-001.verify.json").write_text(json.dumps([rec("T-001", hh)]), encoding="utf-8")
        r = done("T-001")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

        # T-002 carries the refusal cases; a refused acceptance leaves it at review
        (self.flow / "tasks" / "T-002-probe.md").write_text(
            task_file("T-001").replace("T-001", "T-002").replace("t-001-probe", "t-002-probe"), encoding="utf-8")
        self.tool("ledger.py", "add", "T-002", "--title", "Probe", "--stage", "1",
                  "--role", "developer", "--tool", "devin", "--status", "ready")
        rt2, v2 = rt_dir / "T-002.json", rt_dir / "T-002.verify.json"
        rt2.write_text(json.dumps({"taskId": "T-002", "attempts": [
            {"n": 1, "status": "running", "taskId": "T-002"}]}), encoding="utf-8")
        self.tool("ledger.py", "set", "T-002", "--status", "in progress")
        rt2.write_text(json.dumps({"taskId": "T-002", "attempts": [
            {"n": 1, "status": "exited", "taskId": "T-002"},
            {"n": 2, "status": "exited", "taskId": "T-002"}]}), encoding="utf-8")
        self.tool("ledger.py", "set", "T-002", "--status", "review")
        hh2 = gate.sha256(gate.header(task_file("T-002")))

        def rec2(**kw):
            r = rec("T-002", hh2, attempt=2)
            r.update(kw)
            return r

        v2.write_text(json.dumps([rec2(attempt=1)]), encoding="utf-8")  # PASS from the earlier attempt
        r = done("T-002")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("stale", r.stdout + r.stderr)
        v2.write_text(json.dumps([rec2(sha="b" * 40)]), encoding="utf-8")  # a different artifact
        r = done("T-002")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("artifact", r.stdout + r.stderr)
        v2.write_text(json.dumps([rec2(headerHash="0" * 64)]), encoding="utf-8")  # changed requirements
        r = done("T-002")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("stale", r.stdout + r.stderr)
        v2.write_text(json.dumps([rec2(taskId="T-999")]), encoding="utf-8")  # another task's record
        r = done("T-002")
        self.assertNotEqual(r.returncode, 0)
        v2.write_text(json.dumps([rec2(ok="yes")]), encoding="utf-8")  # truthy ok is not a PASS
        r = done("T-002")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("verify records", r.stdout + r.stderr)
        # a live last attempt cannot be accepted even with a fully bound record
        rt2.write_text(json.dumps({"taskId": "T-002", "attempts": [
            {"n": 1, "status": "exited", "taskId": "T-002"},
            {"n": 2, "status": "running", "taskId": "T-002"}]}), encoding="utf-8")
        v2.write_text(json.dumps([rec2()]), encoding="utf-8")
        r = done("T-002")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("exited", r.stdout + r.stderr)
        # the bound record passes once the attempt is exited
        rt2.write_text(json.dumps({"taskId": "T-002", "attempts": [
            {"n": 1, "status": "exited", "taskId": "T-002"},
            {"n": 2, "status": "exited", "taskId": "T-002"}]}), encoding="utf-8")
        r = done("T-002")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_malformed_verify_records_fail_closed(self):
        """A truncated or wrong-shaped verify file stops the gate with a diagnosable error -
        it is never read as 'no evidence'."""
        v = self.flow / "tasks" / ".runtime" / "T-001.verify.json"
        v.parent.mkdir(exist_ok=True)
        for bad in ("{ truncated", '{"n": 1}', '["x", 1]'):
            with self.subTest(bad=bad):
                v.write_text(bad, encoding="utf-8")
                r = subprocess.run([sys.executable, str(self.flow / "tools" / "gate.py"), "verify", "T-001"],
                                   cwd=self.root, env=self.env, capture_output=True, text=True)
                self.assertEqual(r.returncode, 2, bad)
                self.assertIn("verify records", r.stdout + r.stderr, bad)

    def test_malformed_tool_limits_fail_closed(self):
        """A corrupt or wrong-shaped tool-limits.json refuses the launch instead of reading as 'no limits'."""
        lim = self.flow / "tasks" / ".runtime" / "tool-limits.json"
        lim.parent.mkdir(exist_ok=True)
        self.fake_devin('if "%~1"=="auth" (echo ok & exit /b 0)\r\nexit /b 0',
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\nexit 0')
        for bad in ("{ broken", "[]", "null", '{"devin": "not-an-object"}', '{"devin": {"until": 5}}'):
            with self.subTest(bad=bad):
                lim.write_text(bad, encoding="utf-8")
                r = self.launch("T-001", "devin")
                self.assertNotEqual(r.returncode, 0, bad)
                self.assertIn("tool-limits", r.stdout + r.stderr, bad)

    def test_live_argument_is_never_an_empty_string(self):
        """Regression (PS 5.1): a trailing `--live ""` lost its value in Windows PowerShell 5.1, so gate.py
        argparse failed with 'expected one argument'. The launcher emits --live only with a non-empty list.
        Live shells: powershell 5.1 and pwsh in test_launcher_lifecycle; on POSIX run_task.py is the
        launcher itself and needs no shell delegation."""
        gate_calls, task = [], {"id": "T-001", "role": "developer", "workdir": str(self.wt),
                                "worktree": str(self.wt), "checkouts": [], "setup": [], "env": {},
                                "target": "local", "prompt": "p", "model": None, "effort": None,
                                "repos": [""], "baseline": {},
                                "file": str(self.flow / "tasks" / "T-001-probe.md")}

        def fake_gate(cmd, tid, more=()):
            gate_calls.append((cmd, list(more)))
            return {"ok": True, "problems": [], "task": task} if cmd == "preflight" else task

        def fake_run(argv, **kw):  # inside a manual launch the only subprocess is the ledger transition
            self.assertIn("ledger.py", " ".join(map(str, argv)))
            return subprocess.CompletedProcess(argv, 0, "", "")

        rt_dir = Path(self.tmp.name) / "rt"
        rt_dir.mkdir()
        test_endcheck.route_ok(self.flow, "T-001", task["file"], rt_dir=rt_dir)
        # Inside a managed worker the inherited AGENTFLOW_ATTEMPT_ROOT names the real checkout, so the
        # fixture's launcher root is its disposable repo - production nested_check stays untouched.
        with patch.object(run_task, "RT_DIR", rt_dir), \
                patch.object(run_task, "ROOT", self.root), \
                patch.object(run_task, "invoke_gate", side_effect=fake_gate), \
                patch.object(run_task.subprocess, "run", side_effect=fake_run):
            self.assertEqual(run_task.cmd_launch("T-001", None, True, None), 0)
            preflight = [m for c, m in gate_calls if c == "preflight"][-1]
            self.assertEqual(preflight, ["--manual"])
            (rt_dir / "T-001.json").unlink()  # end the manual attempt cleanly for the next launch
            (rt_dir / "T-009.json").write_text(json.dumps(
                {"taskId": "T-009", "attempts": [{"n": 1, "manual": True, "status": "running"}]}))
            self.assertEqual(run_task.cmd_launch("T-002", None, True, None), 0)
        preflight = [m for c, m in gate_calls if c == "preflight"][-1]
        self.assertEqual(preflight[:2], ["--live", "T-009"])
        self.assertNotIn("", preflight)

    # --- real launches with a fake worker ----------------------------------------------------------------------
    def test_launch_status_and_stop_kills_the_tree(self):
        child = Path(self.tmp.name) / "child.pid"
        body = (f'"{sys.executable}" -c "import subprocess,sys,time;'
                f"c=subprocess.Popen([sys.executable,'-c','import time;time.sleep(120)']);"
                f"open({str(child)!r},'w').write(str(c.pid));time.sleep(120)\"")
        self.fake_devin('if "%~1"=="auth" (echo ok & exit /b 0)\r\n' + body + " %*",
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\n' + body + ' "$@"')
        r = self.launch("T-001", "devin")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline and not child.exists():
            time.sleep(0.2)
        self.assertTrue(child.exists(), "fake worker did not start its descendant")
        child_pid = int(child.read_text())
        a = self.attempt()
        self.assertEqual(a["status"], "running")
        self.assertTrue(run_task.alive(a["pid"], a["pidStart"]))
        self.assertIn("T-001", self.launch("--status").stdout)
        r = self.launch("T-001", "--stop")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.attempt()["status"], "error")
        self.assertEqual(self.attempt()["stopReason"], "stopped")
        self.assertTrue(self.attempt()["recovery"]["capturedAt"])
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline and (run_task.alive(a["pid"]) or run_task.alive(child_pid)):
            time.sleep(0.2)
        self.assertFalse(run_task.alive(a["pid"]), "worker survived --stop")
        self.assertFalse(run_task.alive(child_pid), "managed descendant survived --stop")

    @unittest.skipUnless(os.name == "nt", "window evidence is a Windows property")
    def test_worker_and_tool_own_no_window(self):
        """T-066 A-01/A-02: a managed worker and the tool it spawns run on headless consoles
        (CREATE_NO_WINDOW) - no window flash, taskbar button or focus theft. While the fake tool
        lives, MainWindowHandle of both recorded pids must be 0; stdin is DEVNULL so no prompt hangs."""
        self.fake_devin('if "%~1"=="auth" (echo ok & exit /b 0)\r\n'
                        'set /p X=prompt: \r\necho stdin-read:%X%\r\n'
                        "ping -n 8 127.0.0.1 >nul\r\nexit /b 0",
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\n'
                        'read -t 0.1 X <&0 || true\necho "stdin-read:$X"\nsleep 6\nexit 0')
        r = self.launch("T-001", "devin")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        session = self.flow / "tasks" / ".runtime" / "T-001.toolsession.json"
        tpid, a = None, None
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            a = self.attempt()
            if a["status"] == "running" and a.get("pid") and session.exists():
                try:
                    tpid = json.loads(session.read_text(encoding="utf-8"))["pid"]
                except (OSError, ValueError, KeyError):
                    tpid = None
                if tpid:
                    break
            if a["status"] not in ("running", "starting"):
                break
            time.sleep(0.2)
        self.assertIsNotNone(tpid, f"tool session not recorded: {self.attempt()}")
        for name, pid in (("worker", a["pid"]), ("tool", tpid)):
            if not run_task.alive(pid):
                continue  # the process already finished: nothing left to observe
            hwnd = subprocess.run(["powershell", "-NoProfile", "-Command",
                                   f"(Get-Process -Id {pid} -ErrorAction Stop).MainWindowHandle.ToString()"],
                                  capture_output=True, text=True, timeout=30).stdout.strip()
            self.assertEqual(hwnd, "0", f"{name} pid {pid} owns a visible window (handle {hwnd})")
        fin = self.wait_state("exited", timeout=30)
        log = Path(fin["log"]).read_text(encoding="utf-8", errors="replace")
        self.assertIn("stdin-read:", log, "set /p did not return - a prompt would hang the launch")

    def test_stop_with_unconfirmed_pid_identity_keeps_the_lock(self):
        """Regression (T-029): a live process on the recorded pid whose start identity cannot be confirmed
        may be a reused pid. --stop must refuse instead of closing the attempt and freeing the lock, and
        no second claim can start beside it. Verified identity (or the process ending) releases it."""
        p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])
        try:
            rt = self.rt_file
            rt.parent.mkdir(exist_ok=True)
            att = {"n": 1, "tool": "devin", "manual": False, "status": "running",
                   "pid": p.pid, "pidStart": None, "taskId": "T-001"}
            rt.write_text(json.dumps({"taskId": "T-001", "attempts": [att]}), encoding="utf-8")
            self.tool("ledger.py", "set", "T-001", "--status", "in progress")
            # --stop refuses: the pid is alive but its identity is unconfirmed - a diagnosable block
            r = self.launch("T-001", "--stop")
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("start identity", r.stdout + r.stderr)
            self.assertEqual(self.attempt()["status"], "running", "the attempt must not be closed")
            self.assertTrue(run_task.alive(p.pid), "--stop sent a signal to a possibly reused pid")
            # a second claim beside a possibly live worker is refused the same way
            r = self.launch("T-001", "--manual")
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("unconfirmed", r.stdout + r.stderr)
            self.assertEqual(len(json.loads(rt.read_text())["attempts"]), 1)
            self.assertIn("blocked", self.launch("--status").stdout)  # the lock shows as a diagnosable block
            # a recorded start that does not match (a reused pid) blocks identically
            start = run_task.pid_start(p.pid)
            if start is not None:
                att["pidStart"] = start + 10_000_000
                rt.write_text(json.dumps({"taskId": "T-001", "attempts": [att]}), encoding="utf-8")
                r = self.launch("T-001", "--stop")
                self.assertNotEqual(r.returncode, 0)
                self.assertEqual(self.attempt()["status"], "running")
            # the process is really gone: --stop closes the dead attempt and releases the lock
            p.kill()
            p.wait()
            r = self.launch("T-001", "--stop")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(self.attempt()["status"], "error")
        finally:
            p.kill()
            p.wait()

    def test_status_reconciles_a_confirmed_dead_attempt(self):
        """T-274: a recorded-running attempt whose pid is gone is dead, never 'running' -
        --status reports 'dead' AND closes the record, so the dashboard export, the
        ledger claim and every later observer read the same final state."""
        p = subprocess.Popen([sys.executable, "-c", "pass"])
        start = run_task.pid_start(p.pid)
        p.wait()  # the worker vanished without writing a final state
        rt = self.rt_file
        rt.parent.mkdir(exist_ok=True)
        att = {"n": 1, "tool": "devin", "manual": False, "status": "running",
               "pid": p.pid, "pidStart": start, "taskId": "T-001",
               "machineLease": "lease-t001"}
        rt.write_text(json.dumps({"taskId": "T-001", "attempts": [att]}), encoding="utf-8")
        self.tool("ledger.py", "set", "T-001", "--status", "in progress")
        r = self.launch("--status")
        self.assertEqual(r.returncode, 0)
        self.assertIn("dead", r.stdout)
        self.assertNotIn(" running ", r.stdout)
        a = self.attempt()
        self.assertEqual(a["status"], "error")
        self.assertEqual(a["stopReason"], "dead")
        self.assertIsNotNone(a["finishedAt"])
        self.assertIn("recovery", a)
        # a second --status stays 'dead': the reconciled record is stable
        self.assertIn("dead", self.launch("--status").stdout)

    def test_a_reused_pid_stays_running_locked_and_unreconciled(self):
        """A live process of another identity on the recorded pid may be a reused pid:
        never 'dead' and never reconciled - --status derives the block, the record
        keeps 'running' and the task stays locked."""
        p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])
        try:
            start = run_task.pid_start(p.pid)
            rt = self.rt_file
            rt.parent.mkdir(exist_ok=True)
            att = {"n": 1, "tool": "devin", "manual": False, "status": "running",
                   "pid": p.pid, "pidStart": start + 10_000_000 if start is not None else None,
                   "taskId": "T-001"}
            rt.write_text(json.dumps({"taskId": "T-001", "attempts": [att]}), encoding="utf-8")
            self.tool("ledger.py", "set", "T-001", "--status", "in progress")
            r = self.launch("--status")
            self.assertIn("blocked", r.stdout)
            self.assertNotIn("dead", r.stdout)
            self.assertEqual(self.attempt()["status"], "running",
                             "an identity-unconfirmed pid is never reconciled away")
            self.assertTrue(run_task.alive(p.pid), "no signal may reach the other process")
        finally:
            p.kill()
            p.wait()

    def test_a_genuinely_alive_worker_still_reports_running(self):
        """The same record with a live pid and matching start identity stays 'running'
        in both the --status view and the record."""
        p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])
        try:
            start = run_task.pid_start(p.pid)
            if start is None:
                self.skipTest("process start identity is not measurable on this platform")
            rt = self.rt_file
            rt.parent.mkdir(exist_ok=True)
            att = {"n": 1, "tool": "devin", "manual": False, "status": "running",
                   "pid": p.pid, "pidStart": start, "taskId": "T-001"}
            rt.write_text(json.dumps({"taskId": "T-001", "attempts": [att]}), encoding="utf-8")
            r = self.launch("--status")
            self.assertIn("running", r.stdout)
            self.assertNotIn("dead", r.stdout)
            self.assertEqual(self.attempt()["status"], "running")
        finally:
            p.kill()
            p.wait()

    def test_stop_with_a_confirmed_identity_kills_the_worker(self):
        """A verified identity still releases the lock: recorded pid + matching start is ours to kill."""
        p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])
        try:
            start = run_task.pid_start(p.pid)
            if start is None:
                self.skipTest("process start identity is not measurable on this platform")
            att = {"n": 1, "tool": "devin", "manual": False, "status": "running",
                   "pid": p.pid, "pidStart": start, "taskId": "T-001"}
            self.rt_file.parent.mkdir(exist_ok=True)
            self.rt_file.write_text(json.dumps({"taskId": "T-001", "attempts": [att]}), encoding="utf-8")
            self.tool("ledger.py", "set", "T-001", "--status", "in progress")
            r = self.launch("T-001", "--stop")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(self.attempt()["status"], "error")
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline and run_task.alive(p.pid):
                time.sleep(0.2)
            self.assertFalse(run_task.alive(p.pid), "confirmed worker survived --stop")
        finally:
            p.kill()
            p.wait()

    def test_wall_clock_timeout_kills_the_tree_and_records_an_error(self):
        """A tool that ignores any CLI timeout is still bounded: the launcher kills the managed tree,
        records a timeout error and releases the lease. Output streams into the log while running."""
        child = Path(self.tmp.name) / "timeout-child.pid"
        body = ('echo EARLY-STREAMED\r\n'
                f'"{sys.executable}" -c "import subprocess,sys,time;'
                f"c=subprocess.Popen([sys.executable,'-c','import time;time.sleep(300)']);"
                f"open({str(child)!r},'w').write(str(c.pid));time.sleep(300)\"")
        self.fake_devin('if "%~1"=="auth" (echo ok & exit /b 0)\r\n' + body + " %*",
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\necho EARLY-STREAMED\n' + body + ' "$@"')
        r = self.launch("T-001", "devin", env={"AGENTFLOW_WORKER_TIMEOUT": "5"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        a = self.attempt()
        log = Path(a["log"])
        streamed = False
        deadline = time.monotonic() + 20  # captured while the attempt still runs, not only at exit
        while time.monotonic() < deadline:
            if self.attempt()["status"] == "running" and log.is_file() and "EARLY-STREAMED" in log.read_text():
                streamed = True
                break
            if self.attempt()["status"] != "running":
                break
            time.sleep(0.2)
        self.assertTrue(streamed, "tool output did not reach the log while the attempt was running")
        a = self.wait_state("error", timeout=45)
        self.assertIn("wall-clock timeout", a["note"] or "")
        self.assertEqual(a["stopReason"], "timeout")
        self.assertTrue(child.exists(), "fake worker did not start its descendant")
        child_pid = int(child.read_text())
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline and run_task.alive(child_pid):
            time.sleep(0.2)
        self.assertFalse(run_task.alive(child_pid), "managed descendant survived the wall-clock timeout")
        reg = Path(self.env["AGENTFLOW_MACHINE_STATE_DIR"]) / "registry.json"
        self.assertEqual(json.loads(reg.read_text())["leases"], [])  # the lease was released

    def test_unlimited_env_records_null_deadline_and_inherits_no_stale_bound(self):
        """F20a: `0` is the unlimited spelling end-to-end - on the recorded attempt, not just the
        resolved bound. A pre-fields legacy record, a stale T-NNN.env.json launch config (the 2400s
        this host once inherited) and a bounded sibling record never leak into a new attempt; the
        unset spelling resolves the same nulls."""
        legacy = {"n": 1, "taskId": "T-001", "tool": "devin", "manual": False, "status": "exited",
                  "startedAt": "2026-11-01T00:00:00Z", "finishedAt": "2026-11-01T00:10:00Z",
                  "stopReason": "completed"}                    # no workerTimeout/deadline fields
        self.rt_file.parent.mkdir(exist_ok=True)
        self.rt_file.write_text(json.dumps({"taskId": "T-001", "attempts": [legacy]}), encoding="utf-8")
        stale_env = self.rt_file.parent / "T-001.env.json"    # legacy launch-config leftover
        stale_env.write_text(json.dumps({"AGENTFLOW_WORKER_TIMEOUT": "2400",
                                         "AGENTFLOW_TASK_TIMEOUT": "2400"}), encoding="utf-8")
        self.fake_devin('if "%~1"=="auth" (echo ok & exit /b 0)\r\nexit /b 0',
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\nexit 0')
        unlimited = {"AGENTFLOW_WORKER_TIMEOUT": "0", "AGENTFLOW_TASK_TIMEOUT": "0"}
        r = self.launch("T-001", "devin", env=unlimited)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        a = self.attempt()
        self.assertEqual(a["n"], 2)
        self.assertIn("workerTimeout", a)
        self.assertIn("deadline", a)
        self.assertIsNone(a["workerTimeout"], a)
        self.assertIsNone(a["deadline"], a)
        self.assertTrue(run_task.attempt_unbounded(a))
        self.wait_state("exited")
        # a relaunch with both bounds unset records the same nulls beside that history
        r = self.launch("T-001", "devin")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        a = self.attempt()
        self.assertEqual(a["n"], 3)
        self.assertIsNone(a["workerTimeout"], a)
        self.assertIsNone(a["deadline"], a)
        self.wait_state("exited")
        rt = json.loads(self.rt_file.read_text(encoding="utf-8-sig"))
        self.assertNotIn("workerTimeout", rt["attempts"][0])  # the legacy record stays untouched
        self.assertTrue(stale_env.exists())                   # never read nor removed

    def test_positive_env_bounds_land_on_the_recorded_attempt(self):
        """An explicit positive bound still imposes a real wall clock: AGENTFLOW_WORKER_TIMEOUT
        lands verbatim as workerTimeout and startedAt + bound as deadline, and a positive
        AGENTFLOW_TASK_TIMEOUT records the remaining task budget when it clamps tighter."""
        ts = "%Y-%m-%dT%H:%M:%SZ"
        self.fake_devin('if "%~1"=="auth" (echo ok & exit /b 0)\r\nexit /b 0',
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\nexit 0')
        r = self.launch("T-001", "devin", env={"AGENTFLOW_WORKER_TIMEOUT": "2400"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        a = self.attempt()
        self.assertEqual(a["workerTimeout"], 2400)
        started = datetime.strptime(a["startedAt"], ts).replace(tzinfo=timezone.utc)
        deadline = datetime.strptime(a["deadline"], ts).replace(tzinfo=timezone.utc)
        self.assertEqual((deadline - started).total_seconds(), 2400)
        self.wait_state("exited")
        # the task-duration budget clamps the next attempt to what remains of its span
        r = self.launch("T-001", "devin", env={"AGENTFLOW_TASK_TIMEOUT": "7200"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        a = self.attempt()
        rt = json.loads(self.rt_file.read_text(encoding="utf-8-sig"))
        first = datetime.strptime(rt["attempts"][0]["startedAt"], ts).replace(tzinfo=timezone.utc)
        started = datetime.strptime(a["startedAt"], ts).replace(tzinfo=timezone.utc)
        deadline = datetime.strptime(a["deadline"], ts).replace(tzinfo=timezone.utc)
        self.assertGreater(a["workerTimeout"], 7000)
        self.assertLessEqual(a["workerTimeout"], 7200)
        self.assertGreater((deadline - first).total_seconds(), 7000)
        self.assertLessEqual((deadline - first).total_seconds(), 7200)
        self.wait_state("exited")
        # a tighter per-attempt bound wins over a loose task span
        r = self.launch("T-001", "devin",
                        env={"AGENTFLOW_WORKER_TIMEOUT": "45", "AGENTFLOW_TASK_TIMEOUT": "7200"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        a = self.attempt()
        self.assertEqual(a["workerTimeout"], 45)
        started = datetime.strptime(a["startedAt"], ts).replace(tzinfo=timezone.utc)
        deadline = datetime.strptime(a["deadline"], ts).replace(tzinfo=timezone.utc)
        self.assertEqual((deadline - started).total_seconds(), 45)
        self.wait_state("exited")

    def test_recorded_pid_identity_is_verified_before_any_kill(self):
        """A pid whose recorded start cannot be confirmed is not ours: no signal is sent to a possibly
        reused pid (macOS/Linux now measure start via `ps -o lstart=` as a /proc fallback)."""
        p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
        try:
            self.assertTrue(run_task.alive(p.pid))
            real = run_task.pid_start(p.pid)
            if real is None:
                self.skipTest("process start identity is not measurable on this platform")
            self.assertTrue(run_task.alive(p.pid, real))
            self.assertFalse(run_task.alive(p.pid, real + 10_000_000))  # same pid, wrong start: not ours
            if os.name == "nt":  # unmeasurable identity: GetProcessTimes fails
                with patch.object(run_task.ctypes.windll.kernel32, "GetProcessTimes", return_value=0):
                    self.assertFalse(run_task.alive(p.pid, real))
            else:
                with patch.object(run_task, "pid_start", return_value=None):
                    self.assertFalse(run_task.alive(p.pid, real))  # unmeasurable: refuse the pid
        finally:
            p.kill()
            p.wait()

    def test_launch_exit_code_and_limit_detection(self):
        self.fake_devin('if "%~1"=="auth" (echo ok & exit /b 0)\r\necho hit your usage limit. Try again at 3:30 PM.\r\nexit /b 1',
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\necho "hit your usage limit"\nexit 1')
        r = self.launch("T-001", "devin")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        a = self.wait_state("error")
        self.assertEqual(a["exitCode"], 1)
        self.assertTrue(a["limitHit"])
        self.assertEqual(a["limitKind"], "quota")
        self.assertTrue(a["limitPhrase"])
        self.assertEqual(a["stopReason"], "limit")
        self.assertTrue(Path(a["log"]).is_file())

    def test_successful_report_mentioning_quota_is_not_a_limit(self):
        """A worker that exits 0 while its report merely discusses quota/rate-limit test cases must not set
        limitHit - the tool stays usable."""
        self.fake_devin('if "%~1"=="auth" (echo ok & exit /b 0)\r\n'
                        'echo covered rate limit and quota exhaustion cases, all green\r\nexit /b 0',
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\n'
                        'echo "covered rate limit and quota exhaustion cases, all green"\nexit 0')
        r = self.launch("T-001", "devin")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        a = self.wait_state("exited")
        self.assertEqual(a["exitCode"], 0)
        self.assertFalse(a["limitHit"])

    def test_probe_timeouts_kill_the_probe_tree(self):
        """Both access and model probes are bounded by the launcher and their managed children die with them."""
        child = Path(self.tmp.name) / "probe-child.pid"
        hang_cmd = ('if "%~1"=="auth" (echo ok & exit /b 0)\r\n'
                    f'"{sys.executable}" -c "import subprocess,sys,time;'
                    "c=subprocess.Popen([sys.executable,'-c','import time;time.sleep(300)']);"
                    f"open({str(child)!r},'w').write(str(c.pid));time.sleep(300)\"")
        hang_sh = ('if [ "$1" = "auth" ]; then echo ok; exit 0; fi\n'
                   f'"{sys.executable}" -c \'import subprocess,sys,time;'
                   'c=subprocess.Popen([sys.executable,"-c","import time;time.sleep(300)"]);'
                   f'open("{child}","w").write(str(c.pid));time.sleep(300)\'')
        # the account probe hangs with a live descendant
        self.fake_devin('if "%~1"=="--hang" goto :hang\r\nif "%~1"=="auth" (echo ok & exit /b 0)\r\nexit /b 0\r\n'
                        ':hang\r\n' + hang_cmd.split("\r\n", 1)[1],
                        'if [ "$1" = "--hang" ]; then ' + hang_sh.split("\n", 1)[1] + '; fi\n'
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\nexit 0')
        r = self.launch("T-001", "devin", env={"AGENTFLOW_DEVIN_PROBE": "--hang",
                                             "AGENTFLOW_PROBE_TIMEOUT": "3"})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("access check timed out after 3s", r.stdout + r.stderr)
        self.assertFalse(self.rt_file.exists())
        self.assertTrue(child.exists(), "hung probe did not start its descendant")
        child_pid = int(child.read_text())
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline and run_task.alive(child_pid):
            time.sleep(0.2)
        self.assertFalse(run_task.alive(child_pid), "probe descendant survived the probe timeout")
        # the model probe hangs the same way under its own bound
        child.unlink()
        self.fake_devin(hang_cmd, hang_sh, probe="none")
        r = self.launch("T-001", "devin", env={"AGENTFLOW_MODEL_PROBE_TIMEOUT": "3"})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("model inference check timed out after 3s", r.stdout + r.stderr)
        self.assertFalse(self.rt_file.exists())

    def test_failed_handoff_keeps_a_recoverable_attempt(self):
        self.fake_devin('if "%~1"=="auth" (echo ok & exit /b 0)\r\nexit /b 0',
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\nexit 0')
        r = self.launch("T-001", "devin",
                        env={"AGENTFLOW_WORKER_PYTHON": str(Path(self.tmp.name) / "no-such-python")})
        self.assertNotEqual(r.returncode, 0)
        a = self.attempt()
        self.assertEqual(a["status"], "error")
        self.assertIn("launch failed", a["note"] or "")
        self.assertIsNone(a["pid"])
        self.assertIn("in progress", self.tool("ledger.py", "show", "T-001").stdout)
        reg = Path(self.env["AGENTFLOW_MACHINE_STATE_DIR"]) / "registry.json"
        self.assertEqual(json.loads(reg.read_text())["leases"], [])  # the lease went back

    def test_endcheck_violation_then_recheck(self):
        copy = self.wt / ".agentflow" / "tasks" / "T-001-probe.md"
        self.fake_devin(f'if "%~1"=="auth" (echo ok & exit /b 0)\r\necho Outcome: completed>> "{copy}"\r\nexit /b 0',
                        f'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\necho "Outcome: completed" >> "{copy}"\nexit 0')
        r = self.launch("T-001", "devin")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        a = self.wait_state("error")
        self.assertEqual(a["exitCode"], 0)
        self.assertIn("worktree copy", a["note"])
        self.assertEqual(a["stopReason"], "verification")
        r = self.launch("T-001", "--recheck")  # cause not fixed yet
        self.assertEqual(r.returncode, 1)
        main_task = self.flow / "tasks" / "T-001-probe.md"
        main_task.write_text(main_task.read_text(encoding="utf-8") + "Outcome: completed\n", encoding="utf-8")
        r = self.launch("T-001", "--recheck")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.attempt()["status"], "exited")

    # --- recovery: classification, draft capture, takeover, Resume --------------------------------------------------
    def fake_codex(self):
        """A fake codex CLI admitted the same way as fake devin: catalog option, access probe, model probe."""
        (self.flow / "docs" / "model-options.json").write_text(json.dumps({"options": {
            "devin": {"tool": "devin", "model": "swe-2-high", "tier": "high"},
            "codex": {"tool": "codex", "model": "gpt-x", "tier": "high"}}}), encoding="utf-8")
        self.env["AGENTFLOW_CODEX"] = str(fake_tool(
            self.tmp.name, "fake-codex",
            'if "%~1"=="login" (echo ok & exit /b 0)\r\n'
            'if "%~5"=="reply with the single word ok" (echo ok & exit /b 0)\r\necho args: %*\r\nexit /b 0',
            'if [ "$1" = "login" ]; then echo ok; exit 0; fi\n'
            'if [ "$5" = "reply with the single word ok" ]; then echo ok; exit 0; fi\necho "args: $*"\nexit 0'))
        self.env["AGENTFLOW_CODEX_MODEL_PROBE"] = "on"

    def test_failed_attempt_captures_drafts_and_hands_over(self):
        """An implementation failure records its classified end plus the worktree's draft state (paths,
        never contents). A retry on the SAME candidate is no switch and gets no handover; a real
        supported transition to a different candidate carries the recovery handover on its record and
        inside the prompt it receives."""
        (self.wt / "src").mkdir()
        (self.wt / "src" / "a.txt").write_text("base\n", encoding="utf-8")
        test_endcheck.git(self.wt, "add", "src/a.txt")
        test_endcheck.git(self.wt, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "base")
        self.fake_devin('if "%~1"=="auth" (echo ok & exit /b 0)\r\n'
                        'echo changed>> "%CD%\\src\\a.txt"\r\necho new> "%CD%\\draft-note.txt"\r\nexit /b 2',
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\n'
                        'echo changed >> "$PWD/src/a.txt"\necho new > "$PWD/draft-note.txt"\nexit 2')
        self.assertEqual(self.launch("T-001", "devin").returncode, 0)
        a = self.wait_state("error")
        self.assertEqual(a["stopReason"], "implementation")
        self.assertFalse(a["limitHit"])
        repo = a["recovery"]["repos"][0]
        self.assertEqual(repo["branch"], "t-001-probe")
        self.assertTrue(repo["head"])
        self.assertIn("src/a.txt", repo["modified"])
        self.assertIn("draft-note.txt", repo["untracked"])
        self.assertFalse(a["recovery"]["hasResult"])
        # a same-candidate retry is not a switch: the handover still carries the saved
        # context but names no candidate transition
        self.assertEqual(self.launch("T-001", "devin").returncode, 0)
        a = self.wait_state("error")
        self.assertEqual(a["stopReason"], "implementation")
        self.assertIn("'implementation'", a["handover"])
        self.assertIn("1 modified + 1 untracked", a["handover"])
        self.assertNotIn("different candidate", a["handover"])
        # a real supported transition to a different candidate names it and hands over the same context
        self.fake_codex()
        self.assertEqual(self.launch("T-001", "codex").returncode, 0)
        a = self.wait_state("exited")
        self.assertIn("Recovery handover", a["handover"])
        self.assertIn("'implementation'", a["handover"])
        self.assertIn("1 modified + 1 untracked", a["handover"])
        self.assertIn("devin -> codex", a["handover"])
        self.assertIn("Recovery handover", Path(a["log"]).read_text(encoding="utf-8", errors="replace"))
        self.assertEqual(a["stopReason"], "completed")
        self.assertNotIn("recovery", a)  # a completed attempt carries no recovery record

    def test_a_dead_workers_attempt_recovers_and_the_successor_is_told(self):
        """A worker process that died without a final state is closed as 'dead' with a recovery record;
        the draft is preserved and a successor on a different candidate is told what happened."""
        p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
        start = run_task.pid_start(p.pid)
        p.kill()
        p.wait()
        att = {"n": 1, "tool": "devin", "manual": False, "status": "running",
               "pid": p.pid, "pidStart": start, "taskId": "T-001", "log": None}
        self.rt_file.parent.mkdir(exist_ok=True)
        self.rt_file.write_text(json.dumps({"taskId": "T-001", "attempts": [att]}), encoding="utf-8")
        self.tool("ledger.py", "set", "T-001", "--status", "in progress")
        (self.wt / "draft.txt").write_text("kept\n", encoding="utf-8")
        self.fake_devin('if "%~1"=="auth" (echo ok & exit /b 0)\r\nexit /b 0',
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\nexit 0')
        self.assertEqual(self.launch("T-001", "devin").returncode, 0)
        attempts = json.loads(self.rt_file.read_text(encoding="utf-8-sig"))["attempts"]
        self.assertEqual(len(attempts), 2)
        old, new = attempts
        self.assertEqual(old["status"], "error")
        self.assertEqual(old["stopReason"], "dead")
        self.assertIn("draft.txt", old["recovery"]["repos"][0]["untracked"])
        self.assertIn("'dead'", new["handover"])
        self.assertTrue((self.wt / "draft.txt").exists(), "the draft must survive the takeover")
        self.wait_state("exited")

    def test_orphaned_descendant_blocks_the_next_launch(self):
        """A managed child that outlives its worker keeps the task locked: the next launch refuses while
        it runs and proceeds once it is gone (POSIX: session scan; Windows: the worker's job object)."""
        child = Path(self.tmp.name) / "orphan.pid"
        spawn = ("import subprocess,sys;"
                 "c=subprocess.Popen([sys.executable,'-c','import time;time.sleep(120)']);"
                 f"open({str(child)!r},'w').write(str(c.pid))")
        self.fake_devin('if "%~1"=="auth" (echo ok & exit /b 0)\r\n' + f'"{sys.executable}" -c "{spawn}"\r\nexit /b 0',
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\n' + f'"{sys.executable}" -c "{spawn}"\nexit 0')
        self.assertEqual(self.launch("T-001", "devin").returncode, 0)
        self.wait_state("exited")
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline and not child.exists():
            time.sleep(0.1)
        self.assertTrue(child.exists(), "fake worker did not leave its orphan")
        child_pid = int(child.read_text())
        try:
            r = self.launch("T-001", "devin")
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("managed processes", r.stdout + r.stderr)
            self.assertEqual(len(json.loads(self.rt_file.read_text())["attempts"]), 1)
        finally:
            if os.name == "nt":
                subprocess.run(["taskkill", "/PID", str(child_pid), "/F"], capture_output=True)
            else:
                os.kill(child_pid, 9)
        r = self.launch("T-001", "devin")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.wait_state("exited")

    def test_resume_sha_keeps_drafts_bad_sha_refuses_and_start_fresh_resets(self):
        """`Resume: <sha>` continues the preserved worktree (the commit must be an ancestor - drafts are
        never silently discarded); `Resume: start fresh` resets and cleans only this worktree."""
        self.fake_devin('if "%~1"=="auth" (echo ok & exit /b 0)\r\necho draft> "%CD%\\draft.txt"\r\nexit /b 2',
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\necho draft > "$PWD/draft.txt"\nexit 2')
        self.assertEqual(self.launch("T-001", "devin").returncode, 0)
        self.wait_state("error")
        task = self.flow / "tasks" / "T-001-probe.md"
        src = task.read_text(encoding="utf-8")

        def resume(value):
            task.write_text(src.replace("Resume: none", f"Resume: {value}"), encoding="utf-8")

        test_endcheck.git(self.root, "-c", "user.name=t", "-c", "user.email=t@t",
                          "commit", "--allow-empty", "-qm", "elsewhere")
        off_branch = subprocess.check_output(["git", "-C", str(self.root), "rev-parse", "HEAD"],
                                             text=True).strip()
        resume(off_branch)
        r = self.launch("T-001", "--manual")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("not an ancestor", r.stdout + r.stderr)
        self.assertTrue((self.wt / "draft.txt").exists())
        head = subprocess.check_output(["git", "-C", str(self.wt), "rev-parse", "HEAD"], text=True).strip()
        resume(head)
        self.assertEqual(self.launch("T-001", "--manual").returncode, 0)
        self.assertTrue((self.wt / "draft.txt").exists(), "Resume: <sha> must keep the draft")
        self.assertIn("'implementation'", self.attempt()["handover"])
        self.assertEqual(self.launch("T-001", "--mark-finished").returncode, 0)
        (self.wt / "draft.txt").write_text("draft again\n", encoding="utf-8")
        (self.wt / "src").mkdir(exist_ok=True)
        (self.wt / "src" / "a.txt").write_text("dirty\n", encoding="utf-8")  # untracked + nothing tracked
        resume("start fresh")
        self.assertEqual(self.launch("T-001", "--manual").returncode, 0)
        self.assertFalse((self.wt / "draft.txt").exists())
        self.assertFalse((self.wt / "src" / "a.txt").exists())
        self.assertEqual(subprocess.run(["git", "-C", str(self.wt), "status", "--porcelain"],
                                        capture_output=True, text=True).stdout.strip(), "")
        self.assertIn("start fresh", self.attempt()["handover"])
        self.assertEqual(self.launch("T-001", "--mark-finished").returncode, 0)

    def test_group_scoped_limit_blocks_and_quota_group_is_recorded(self):
        """A '<tool>:<group>' hold applies only to that quota group; the attempt records the group its
        tool+model consumes so a successor on another group is not blocked."""
        (self.flow / "docs").mkdir(exist_ok=True)
        (self.flow / "docs" / "model-options.json").write_text(json.dumps({
            "policy": "test", "options": {
                "devin": {"tool": "devin", "quota_group": "dv"},
                "devin-9": {"tool": "devin", "model_by_effort": {"high": "test-model-9"},
                            "quota_group": "dg"}}}), encoding="utf-8")
        task = self.flow / "tasks" / "T-001-probe.md"
        task.write_text(task.read_text(encoding="utf-8")
                        .replace("Tool: devin", "Tool: devin\nModel: test-model-9"), encoding="utf-8")
        lim = self.flow / "tasks" / ".runtime" / "tool-limits.json"
        lim.parent.mkdir(exist_ok=True)
        until = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + 3600))
        rec = {"until": until, "reason": "test", "at": until}
        self.fake_devin('if "%~1"=="auth" (echo ok & exit /b 0)\r\nexit /b 0',
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\nexit 0')
        lim.write_text(json.dumps({"devin:dg": rec}), encoding="utf-8")
        r = self.launch("T-001", "devin")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("devin group dg is limited", r.stdout + r.stderr)
        lim.write_text(json.dumps({"devin:other": rec}), encoding="utf-8")  # another group's hold stays out
        r = self.launch("T-001", "devin")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        a = self.wait_state("exited")
        self.assertEqual(a["quotaGroup"], "dg")
        self.assertEqual(a["resourceCheck"]["quotaGroup"], "dg")

    def test_tool_wide_limit_names_the_tool_not_the_sessions_group(self):
        """A bare '<tool>' hold blocks every session of that tool, and the refusal names the
        tool-wide hold - not the session's own quota group."""
        (self.flow / "docs").mkdir(exist_ok=True)
        (self.flow / "docs" / "model-options.json").write_text(json.dumps({
            "policy": "test", "options": {
                "devin": {"tool": "devin", "quota_group": "dv"},
                "devin-9": {"tool": "devin", "model_by_effort": {"high": "test-model-9"},
                            "quota_group": "dg"}}}), encoding="utf-8")
        task = self.flow / "tasks" / "T-001-probe.md"
        task.write_text(task.read_text(encoding="utf-8")
                        .replace("Tool: devin", "Tool: devin\nModel: test-model-9"), encoding="utf-8")
        lim = self.flow / "tasks" / ".runtime" / "tool-limits.json"
        lim.parent.mkdir(exist_ok=True)
        until = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + 3600))
        self.fake_devin('if "%~1"=="auth" (echo ok & exit /b 0)\r\nexit /b 0',
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\nexit 0')
        lim.write_text(json.dumps({"devin": {"until": until, "reason": "test", "at": until}}),
                       encoding="utf-8")
        r = self.launch("T-001", "devin")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("devin is limited until", r.stdout + r.stderr)
        self.assertNotIn("devin group dg is limited", r.stdout + r.stderr)

    # --- resource and permission preflight ----------------------------------------------------------------------
    def test_missing_executable_refuses_before_anything_is_created(self):
        r = self.launch("T-001", "devin",
                        env={"AGENTFLOW_DEVIN": str(Path(self.tmp.name) / "no-devin-here")})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("executable not found", r.stdout + r.stderr)
        self.assertFalse(self.rt_file.exists())
        self.assertIn("ready", self.tool("ledger.py", "show", "T-001").stdout)

    def test_unsupported_or_failing_access_probe_blocks_unattended_launch(self):
        self.fake_devin('if "%~1"=="auth" (echo ok & exit /b 0)\r\nif "%~1"=="--probe-fail" exit /b 3\r\n'
                        'if "%~1"=="--probe-ok" (echo ok & exit /b 0)\r\nexit /b 0',
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\n'
                        'if [ "$1" = "--probe-fail" ]; then exit 3; fi\n'
                        'if [ "$1" = "--probe-ok" ]; then echo ok; exit 0; fi\nexit 0')
        r = self.launch("T-001", "devin", env={"AGENTFLOW_DEVIN_PROBE": "off"})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("no supported model-access check", r.stdout + r.stderr)
        r = self.launch("T-001", "devin", env={"AGENTFLOW_DEVIN_PROBE": "--probe-fail"})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("access check failed (exit 3)", r.stdout + r.stderr)
        self.assertFalse(self.rt_file.exists())
        # a working override records its source; nothing about the account is stored
        r = self.launch("T-001", "devin", env={"AGENTFLOW_DEVIN_PROBE": "--probe-ok"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        a = self.attempt()
        self.assertEqual(a["resourceCheck"]["probeSource"], "env")
        self.assertIsNone(a["resourceCheck"]["probe"])  # operator argv is never serialized
        self.assertTrue(a["resourceCheck"]["probeHash"])
        self.assertEqual(a["resourceCheck"]["limits"], "clear")
        self.wait_state("exited")

    def test_selected_model_inference_probe_required_denied_and_recorded(self):
        """An unattended launch proves the selected model can run inference (an explicit opt-in, bounded check):
        account access alone is not entitlement, custom probe modes fail closed, auth success with the model
        denied fails closed."""
        self.fake_devin('if "%~1"=="auth" (echo ok & exit /b 0)\r\nexit /b 0',
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\nexit 0')
        env = dict(self.env)
        env.pop("AGENTFLOW_DEVIN_MODEL_PROBE", None)  # no opt-in: fail closed, never a surprise paid call
        r = subprocess.run([sys.executable, str(self.flow / "tools" / "run_task.py"), "T-001", "devin"],
                           cwd=self.root, env=env, capture_output=True, text=True, errors="replace", timeout=45)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("inference check", r.stdout + r.stderr)
        self.assertFalse(self.rt_file.exists())
        r = self.launch("T-001", "devin", env={"AGENTFLOW_DEVIN_MODEL_PROBE": "off"})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("inference check", r.stdout + r.stderr)
        # custom argv - including a catalog/auth call that would exit 0 - is not model evidence: fail closed
        for bad in ("catalog", "auth status", "--infer {model}", "on extra"):
            r = self.launch("T-001", "devin", env={"AGENTFLOW_DEVIN_MODEL_PROBE": bad})
            self.assertNotEqual(r.returncode, 0, bad)
            self.assertIn("accepts only `on`", r.stdout + r.stderr, bad)
            self.assertFalse(self.rt_file.exists(), bad)
        # account access succeeds but inference with the selected model is denied
        self.fake_devin('if "%~1"=="auth" (echo ok & exit /b 0)\r\nexit /b 0',
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\nexit 0', probe="deny")
        r = self.launch("T-001", "devin")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("inference with the selected model", r.stdout + r.stderr)
        self.assertFalse(self.rt_file.exists())
        # `on` opts into the built-in bounded check; the task's concrete model is appended with the tool's flag
        # and recorded with source, time and outcome
        self.fake_devin('if "%~1"=="auth" (echo ok & exit /b 0)\r\nexit /b 0',
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\nexit 0')
        task = self.flow / "tasks" / "T-001-probe.md"
        task.write_text(task.read_text(encoding="utf-8").replace("Tool: devin", "Tool: devin\nModel: test-model-9"),
                        encoding="utf-8")
        r = self.launch("T-001", "devin")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        mp = self.attempt()["resourceCheck"]["modelProbe"]
        self.assertEqual((mp["model"], mp["source"], mp["result"]), ("test-model-9", "builtin", "ok"))
        self.assertEqual(mp["argv"][:2], ["-p", "reply with the single word ok"])
        self.assertEqual(mp["argv"][-2:], ["--model", "test-model-9"])
        self.assertTrue(mp["at"] and mp["timeout"])
        self.wait_state("exited")

    def test_probe_secrets_are_never_serialized(self):
        """Operator probe argv is recorded only as a hash and never shown in diagnostics, whatever shape the
        secret takes; probe output is never recorded; no env handover file is written (dummy secrets only)."""
        secrets = ["DUMMY-TOKEN-VALUE-0123456789abcdef", "hunter2", "--config hunter2"]
        self.fake_devin('if "%~1"=="--token" exit /b 2\r\nif "%~1"=="hunter2" exit /b 2\r\n'
                        'if "%~1"=="--config" exit /b 2\r\nif "%~1"=="auth" (echo ok & exit /b 0)\r\nexit /b 0',
                        'for a in "$@"; do case "$a" in --token|hunter2|--config) exit 2;; esac; done\n'
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\nexit 0')
        for probe in (f"--token {secrets[0]}", secrets[1], secrets[2]):
            r = self.launch("T-001", "devin", env={"AGENTFLOW_DEVIN_PROBE": probe})
            self.assertNotEqual(r.returncode, 0, probe)
            out = r.stdout + r.stderr
            for s in ("DUMMY-TOKEN-VALUE-0123456789abcdef", "hunter2"):
                self.assertNotIn(s, out, probe)
            self.assertNotIn("--config", out, probe)
            self.assertFalse(self.rt_file.exists(), probe)
        # a secret inside the model-probe variable fails closed without leaking anywhere
        r = self.launch("T-001", "devin", env={"AGENTFLOW_DEVIN_MODEL_PROBE": f"--api-key {secrets[0]}"})
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn(secrets[0], r.stdout + r.stderr)
        # a succeeding secret-bearing account probe leaves only a hash in the recorded evidence
        self.fake_devin('if "%~1"=="--token" (echo ok & exit /b 0)\r\n'
                        'if "%~1"=="auth" (echo ok & exit /b 0)\r\nexit /b 0',
                        'if [ "$1" = "--token" ]; then echo ok; exit 0; fi\n'
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\nexit 0')
        r = self.launch("T-001", "devin",
                        env={"AGENTFLOW_DEVIN_PROBE": f"--token {secrets[0]}",
                             "AGENTFLOW_DEVIN_ARGS": f"--flag {secrets[1]}"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        check = self.attempt()["resourceCheck"]
        self.assertEqual(check["probeSource"], "env")
        self.assertIsNone(check["probe"])
        self.assertTrue(check["probeHash"])
        self.wait_state("exited")
        raw = self.rt_file.read_text(encoding="utf-8-sig")
        for s in secrets[:2]:
            self.assertNotIn(s, raw)
            self.assertNotIn(s, r.stdout + r.stderr)
        a = self.attempt()
        self.assertNotIn("toolArgs", a)
        self.assertTrue(a["toolArgsHash"])
        # no plaintext env handover file was ever written for the attempt
        self.assertFalse((self.rt_file.parent / "T-001.env.json").exists())

    def test_observed_limit_and_full_machine_slot_wait(self):
        lim = self.flow / "tasks" / ".runtime" / "tool-limits.json"
        lim.parent.mkdir(exist_ok=True)
        until = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + 3600))
        lim.write_text(json.dumps({"devin": {"until": until, "reason": "test", "at": until}}), encoding="utf-8")
        self.fake_devin('if "%~1"=="auth" (echo ok & exit /b 0)\r\nexit /b 0',
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\nexit 0')
        r = self.launch("T-001", "devin")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("limited until", r.stdout + r.stderr)
        lim.unlink()
        helper = self.flow / "tools" / "machine_capacity.py"
        env = dict(self.env, AGENTFLOW_MACHINE_DEVIN_MAX="1")
        claim = subprocess.run([sys.executable, str(helper), "claim", "devin", str(self.root), "other",
                                "--pid", str(os.getpid())], env=env, capture_output=True, text=True)
        token = claim.stdout.strip()
        self.assertTrue(token, claim.stdout + claim.stderr)
        try:
            r = self.launch("T-001", "devin", env={"AGENTFLOW_MACHINE_DEVIN_MAX": "1"})
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("machine capacity wait", r.stdout + r.stderr)
        finally:
            subprocess.run([sys.executable, str(helper), "release", token], env=env, check=True)

    def test_dispatch_grant_becomes_the_worker_lease(self):
        self.fake_devin(f'if "%~1"=="auth" (echo ok & exit /b 0)\r\n"{sys.executable}" -c "import time;time.sleep(1)"\r\nexit /b 0',
                        f'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\n"{sys.executable}" -c "import time;time.sleep(1)"\nexit 0')
        env = {**self.env, "AGENTFLOW_SHARED_DISPATCHER": "active", "PYTHONPATH": str(self.flow / "tools")}
        setup = ("import dispatch; from pathlib import Path; "
                 f"p=Path({json.dumps(str(self.root))}); dispatch.register(p, [('T-001','devin')]); "
                 "token,reason=dispatch.request(p,'T-001','devin'); "
                 "print(token or reason); raise SystemExit(0 if token else 1)")
        claim = subprocess.run([sys.executable, "-c", setup], cwd=self.root, env=env,
                               capture_output=True, text=True, timeout=15)
        self.assertEqual(claim.returncode, 0, claim.stdout + claim.stderr)
        r = self.launch("T-001", "devin", "--dispatch-grant", claim.stdout.strip(), env=env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.wait_state("exited")
        state = json.loads((Path(self.env["AGENTFLOW_MACHINE_STATE_DIR"]) / "registry.json").read_text())
        self.assertEqual(state["dispatch"]["grants"], [])
        self.assertEqual(state["leases"], [])

    def test_wrong_grant_is_refused(self):
        r = self.launch("T-001", "devin", "--dispatch-grant", "not-a-real-grant",
                        env={"AGENTFLOW_DEVIN": "unused"})
        self.assertNotEqual(r.returncode, 0)
        # the executable check fires before the grant exchange: give a real fake to reach the grant
        self.fake_devin('if "%~1"=="auth" (echo ok & exit /b 0)\r\nexit /b 0',
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\nexit 0')
        r = self.launch("T-001", "devin", "--dispatch-grant", "not-a-real-grant")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("grant", r.stdout + r.stderr)

    # --- tester checkout isolation and Setup link safety ---------------------------------------------------------
    def test_tester_checkout_removed_and_link_target_untouched(self):
        (self.root / "assets").mkdir()
        (self.root / "assets" / "keep.txt").write_text("keep\n", encoding="utf-8")
        test_endcheck.git(self.root, "add", "assets/keep.txt")
        test_endcheck.git(self.root, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "assets")
        (self.wt / "src").mkdir()
        (self.wt / "src" / "a.txt").write_text("product\n", encoding="utf-8")
        test_endcheck.git(self.wt, "add", "src/a.txt")
        test_endcheck.git(self.wt, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "product")
        sha = subprocess.check_output(["git", "-C", str(self.wt), "rev-parse", "HEAD"], text=True).strip()
        main_task = self.flow / "tasks" / "T-001-probe.md"
        main_task.write_text(main_task.read_text(encoding="utf-8") + f"Outcome: completed\nChange: {sha}\n",
                             encoding="utf-8")
        self.assertEqual(self.launch("T-001", "--manual").returncode, 0)
        self.assertEqual(self.launch("T-001", "--mark-finished").returncode, 0)
        self.tool("ledger.py", "set", "T-001", "--status", "review")
        tester = f"""# T-002: Check T-001

Role: tester
Tool: devin
Stage: 1
Depends on: T-001
Verifies: T-001 @ {sha}
Resume: none
Routing exception: disposable test fixture

## Allowed files

- `evidence/` - tester notes

## Acceptance criteria

- [ ] C-01: checked

## Checks

- `python -c "print(1)"` - probe

## Setup

- link: assets

## Result
"""
        (self.flow / "tasks" / "T-002-check.md").write_text(tester, encoding="utf-8")
        test_endcheck.route_ok(self.flow, "T-002", self.flow / "tasks" / "T-002-check.md")
        self.tool("ledger.py", "add", "T-002", "--title", "Check", "--stage", "1",
                  "--role", "tester", "--tool", "devin", "--status", "ready")
        checkout = Path(f"{self.wt}.t-002")
        r = self.launch("T-002", "--manual")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue((checkout / "src" / "a.txt").is_file(), "detached checkout missing the change")
        link = checkout / "assets"
        self.assertTrue(link.exists(), "Setup link was not created in the checkout")
        self.assertEqual(self.launch("T-002", "--mark-finished").returncode, 0)
        self.assertFalse(checkout.exists(), "disposable checkout was not removed")
        self.assertEqual((self.root / "assets" / "keep.txt").read_text(), "keep\n",
                         "cleanup followed the junction and emptied its target")

    # --- bounded autonomy: recorded identity, launch budgets, nested sessions -----------------------------------
    def test_attempt_records_launch_identity(self):
        """B-01: every attempt stores the requested Model/effort, the resolved launch argv in safe
        form (prompt and machine args masked, never serialized), the tool's CLI version, and the
        model/effort the tool itself reported. The managed session carries the attempt marker."""
        task = self.flow / "tasks" / "T-001-probe.md"
        task.write_text(task.read_text(encoding="utf-8").replace(
            "Tool: devin", "Tool: devin\nModel: test-model-x, effort=high"), encoding="utf-8")
        self.fake_devin('if "%~1"=="--version" (echo fake-devin 9.9.9 & exit /b 0)\r\n'
                        'if "%~1"=="auth" (echo ok & exit /b 0)\r\n'
                        'echo model: test-model-x\r\n'
                        'echo reasoning effort: high\r\n'
                        'echo attempt-marker %AGENTFLOW_ATTEMPT%\r\n',
                        'if [ "$1" = "--version" ]; then echo fake-devin 9.9.9; exit 0; fi\n'
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\n'
                        'echo "model: test-model-x"\n'
                        'echo "reasoning effort: high"\n'
                        'echo "attempt-marker $AGENTFLOW_ATTEMPT"\n')
        self.env["AGENTFLOW_DEVIN_ARGS"] = "--token s3cr3t --model machine-default"
        r = self.launch("T-001", "devin")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        a = self.wait_state("exited")
        self.assertEqual(a["requestedModel"], "test-model-x")
        self.assertEqual(a["requestedEffort"], "high")
        self.assertEqual(a["toolVersion"], "fake-devin 9.9.9")
        self.assertEqual(a["effectiveModel"], "test-model-x")
        self.assertEqual(a["effectiveEffort"], "high")
        shown = a["launch"]["argv"]
        self.assertIn("<prompt>", shown)
        self.assertIn("test-model-x", shown)                  # the task's Model line is not secret
        self.assertGreaterEqual(shown.count("<env arg>"), 2)  # --token s3cr3t (the machine --model was overridden)
        self.assertNotIn("s3cr3t", " ".join(shown))           # machine args never reach the record
        self.assertNotIn("machine-default", " ".join(shown))
        self.assertIn("attempt-marker T-001#1", Path(a["log"]).read_text(encoding="utf-8", errors="replace"))

    def test_quoted_env_args_reach_the_spawned_argv_as_one_element(self):
        """T-252/Q-01..Q-03: a quoted path in AGENTFLOW_<TOOL>_ARGS arrives at the tool as ONE argv
        element - proof on the captured spawned argv (the fake CLI records every argument it was
        exec'd with), not only on split_args' return. Metacharacters pass through unexpanded."""
        dump = Path(self.tmp.name) / "argv.jsonl"
        prog_cmd = f"import sys,json;open(r'{dump}','a').write(json.dumps(sys.argv[1:])+'\\n')"
        prog_sh = f'import sys,json;open("{dump}","a").write(json.dumps(sys.argv[1:])+"\\n")'
        self.fake_devin('if "%~1"=="--version" (echo fake-devin 9.9.9 & exit /b 0)\r\n'
                        'if "%~1"=="auth" (echo ok & exit /b 0)\r\n'
                        f'"{sys.executable}" -c "{prog_cmd}" %*\r\nexit /b 0',
                        'if [ "$1" = "--version" ]; then echo fake-devin 9.9.9; exit 0; fi\n'
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\n'
                        f'"{sys.executable}" -c \'{prog_sh}\' "$@"\nexit 0')
        r = self.launch("T-001", "devin", env={
            "AGENTFLOW_DEVIN_ARGS": '--profile "C:\\My Tools\\x" --flag "a b" '
                                    '--meta $HOME --meta `id` --plain x'})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.wait_state("exited")
        calls = [json.loads(line) for line in dump.read_text(encoding="utf-8").splitlines() if line]
        self.assertEqual(len(calls), 1, calls)  # probes exit early in the fake; only the worker dumps
        worker = calls[0]
        i = worker.index("--profile")
        self.assertEqual(worker[i + 1], "C:\\My Tools\\x")   # ONE element, quoting stripped
        self.assertNotIn("C:\\My", worker)                   # never shredded at the space
        self.assertNotIn("Tools\\x", worker)
        self.assertIn("a b", worker)
        self.assertIn("$HOME", worker)                       # no variable expansion
        self.assertIn("`id`", worker)                        # no command substitution
        self.assertIn("x", worker)

    def test_malformed_env_quoting_refuses_the_launch(self):
        """T-252/Q-04: unbalanced quoting in env args is a diagnosable refusal before any attempt is
        created - the message names the variable and never echoes the (possibly secret) value."""
        r = self.launch("T-001", "devin", env={"AGENTFLOW_DEVIN_ARGS": '--profile "C:\\unclosed'})
        self.assertNotEqual(r.returncode, 0)
        out = r.stdout + r.stderr
        self.assertIn("unterminated double-quoted string", out)
        self.assertIn("AGENTFLOW_DEVIN_ARGS", out)
        self.assertNotIn("unclosed", out)
        attempts = (json.loads(self.rt_file.read_text(encoding="utf-8-sig"))["attempts"]
                    if self.rt_file.exists() else [])
        self.assertEqual(attempts, [])                       # refused before the attempt was created

    def test_attempt_identity_is_unknown_when_the_tool_reports_nothing(self):
        """Unavailable runtime identity is 'unknown', never guessed; a missing Model line stays null."""
        self.fake_devin('if "%~1"=="--version" exit /b 7\r\n'
                        'if "%~1"=="auth" (echo ok & exit /b 0)\r\n'
                        'exit /b 0\r\n',
                        'if [ "$1" = "--version" ]; then exit 7; fi\n'
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\n'
                        'exit 0\n')
        r = self.launch("T-001", "devin")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        a = self.wait_state("exited")
        self.assertIsNone(a["requestedModel"])
        self.assertEqual(a["toolVersion"], "unknown")
        self.assertEqual(a["effectiveModel"], "unknown")
        self.assertEqual(a["effectiveEffort"], "unknown")

    def test_manual_attempt_records_requested_model_and_unknown_runtime(self):
        r = self.launch("T-001", "--manual")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        a = self.attempt()
        self.assertIsNone(a["requestedModel"])
        self.assertEqual(a["toolVersion"], "unknown")
        self.assertEqual(a["effectiveModel"], "unknown")
        self.assertNotIn("launch", a)  # nothing was launched: no resolved argv exists to record

    def test_attempt_and_duration_budgets_refuse_new_attempts(self):
        """B-03: attempts are bounded and the task-duration cap is an opt-in; a refused launch
        adds no attempt."""
        env = {"AGENTFLOW_MAX_ATTEMPTS": "2"}
        self.assertEqual(self.launch("T-001", "--manual", env=env).returncode, 0)
        self.assertEqual(self.launch("T-001", "--mark-finished").returncode, 0)
        self.assertEqual(self.launch("T-001", "--manual", env=env).returncode, 0)
        self.assertEqual(self.launch("T-001", "--mark-finished").returncode, 0)
        r = self.launch("T-001", "--manual", env=env)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("attempt budget", r.stdout + r.stderr)
        self.assertEqual(len(json.loads(self.rt_file.read_text())["attempts"]), 2)
        rt = json.loads(self.rt_file.read_text())
        rt["attempts"][0]["startedAt"] = "2020-01-01T00:00:00Z"   # task time is bound to attempt 1's start
        self.rt_file.write_text(json.dumps(rt), encoding="utf-8")
        r = self.launch("T-001", "--manual",
                        env={"AGENTFLOW_MAX_ATTEMPTS": "9", "AGENTFLOW_TASK_TIMEOUT": "3600"})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("duration budget", r.stdout + r.stderr)
        self.assertEqual(len(json.loads(self.rt_file.read_text())["attempts"]), 2)
        # no configured cap: the same old attempt 1 refuses nothing - unlimited is the default
        r = self.launch("T-001", "--manual", env={"AGENTFLOW_MAX_ATTEMPTS": "9"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.launch("T-001", "--mark-finished").returncode, 0)
        # `0` is the documented unlimited spelling and behaves like an unset cap
        r = self.launch("T-001", "--manual",
                        env={"AGENTFLOW_MAX_ATTEMPTS": "9", "AGENTFLOW_TASK_TIMEOUT": "0"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.launch("T-001", "--mark-finished").returncode, 0)

    def test_repeated_identical_failures_stop_relaunching(self):
        """B-03/B-06: the same failure signature repeated to the cap refuses another attempt."""
        self.assertEqual(self.launch("T-001", "--manual").returncode, 0)
        self.assertEqual(self.launch("T-001", "--mark-finished").returncode, 0)
        rt = json.loads(self.rt_file.read_text())
        for i, secs in ((2, 12), (3, 99)):  # only the volatile detail differs: one signature
            rt["attempts"].append({"n": i, "taskId": "T-001", "tool": "devin", "status": "error",
                                   "exitCode": 1, "stopReason": "implementation",
                                   "note": f"worker died after {secs}s"})
        self.rt_file.write_text(json.dumps(rt), encoding="utf-8")
        r = self.launch("T-001", "--manual", env={"AGENTFLOW_MAX_IDENTICAL_FAILURES": "2"})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("identical failures", r.stdout + r.stderr)
        self.assertEqual(len(json.loads(self.rt_file.read_text())["attempts"]), 3)
        rt["attempts"].append({"n": 4, "taskId": "T-001", "tool": "devin", "status": "error",
                               "exitCode": 1, "stopReason": "implementation",
                               "note": "a different failure"})
        self.rt_file.write_text(json.dumps(rt), encoding="utf-8")
        r = self.launch("T-001", "--manual", env={"AGENTFLOW_MAX_IDENTICAL_FAILURES": "2"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)  # the chain is broken: launch again
        self.assertEqual(self.launch("T-001", "--mark-finished").returncode, 0)

    def test_tool_switch_budget(self):
        """B-03: platform switches are bounded; a manual attempt is not a platform switch."""
        self.assertEqual(self.launch("T-001", "--manual").returncode, 0)
        self.assertEqual(self.launch("T-001", "--mark-finished").returncode, 0)
        rt = json.loads(self.rt_file.read_text())
        for i, tool in enumerate(("codex", "claude"), start=2):
            rt["attempts"].append({"n": i, "taskId": "T-001", "tool": tool, "status": "error",
                                   "exitCode": 1, "stopReason": "implementation"})
        self.rt_file.write_text(json.dumps(rt), encoding="utf-8")
        env = {"AGENTFLOW_MAX_TOOL_SWITCHES": "2"}
        r = self.launch("T-001", "devin", env=env)   # a third distinct platform exceeds the cap
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("platform", r.stdout + r.stderr)
        r = self.launch("T-001", "--manual", env=env)  # the human's own session is not a switch
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.launch("T-001", "--mark-finished").returncode, 0)

    def test_nested_launches_need_a_delegate_rule(self):
        """B-04: a session marked AGENTFLOW_ATTEMPT/AGENTFLOW_ATTEMPT_ROOT is a worker; a launch whose own
        root equals the marker is a nested helper - refused unless a project Preflight delegates it."""
        nested = {"AGENTFLOW_ATTEMPT": "T-900#1", "AGENTFLOW_ATTEMPT_ROOT": str(Path(self.root).resolve())}
        r = self.launch("T-001", "--manual", env=nested)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("delegat", r.stdout + r.stderr)
        self.assertFalse(self.rt_file.exists())
        r = self.launch("T-001", "--manual",
                        env={"AGENTFLOW_ATTEMPT": "T-900#1",
                             "AGENTFLOW_ATTEMPT_ROOT": str(Path(self.tmp.name) / "elsewhere")})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)  # another checkout is not this helper
        self.assertEqual(self.launch("T-001", "--mark-finished").returncode, 0)
        docs = self.flow / "docs"
        docs.mkdir(exist_ok=True)
        (docs / "engineering-rules.md").write_text(
            "# rules\n\n## Preflight\n\n- delegate: on\n", encoding="utf-8")
        r = self.launch("T-001", "--manual", env=nested)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


# The retired Stage 9 exception entry, reproduced verbatim except the flow-dir name (__FLOW__):
# tasks/.runtime/stage9-human-launch.py patched route.admission so a Stage 9 devin swe-2-max
# Developer/Tester launch ran on 'human-exception' evidence with no Jev assessment. T-194 made the
# 'Routing exception:' header a note; T-281 makes the launch boundary refuse that evidence source.
STAGE9_HUMAN_LAUNCH = '''"""Temporary orchestration entry for the explicit Stage 9 human exception.

Not template product code. It delegates worktree setup, probes, limits,
process handling and evidence collection to the unmodified official launcher.
Only routing admission is supplied from the recorded human authorization.
"""
import argparse
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(root / "__FLOW__" / "tools"))
import gate
import route
import run_task

parser = argparse.ArgumentParser()
parser.add_argument("task")
args = parser.parse_args()
original_admission = route.admission


def authorized_repair_admission(task, tool, rt_dir=None):
    if task["id"] != args.task:
        return original_admission(task, tool, rt_dir)
    text = Path(task["file"]).read_text(encoding="utf-8-sig")
    if (gate.field(gate.header(text), "Stage") != "9"
            or task["role"] not in ("developer", "tester")
            or tool != "devin" or task["model"] != "swe-2-max"):
        return ["human repair exception requires Stage 9 Developer/Tester on Devin swe-2-max"], None
    required = {"effort": "max", "complexity": 2.0}
    problems = route.identity_problems(required, tool, task["model"], task["effort"])
    if problems:
        return problems, None
    evidence = {
        "source": "human-exception",
        "requirementsHash": gate.requirements_hash(text),
        "required": required,
        "reason": "Explicit user-authorized temporary Stage 9 repair exception, 2026-11-11",
        "admitted": {"tool": tool, "model": task["model"], "effort": task["effort"]},
    }
    route._log(args.task, {"event": "human-exception", "task": args.task,
                          "at": route.now_iso(), **evidence}, rt_dir)
    print(args.task + ": explicit human repair exception; other launcher checks remain active.")
    return [], evidence


route.admission = authorized_repair_admission
raise SystemExit(run_task.cmd_launch(args.task, "devin", False, None))
'''

# The same patched admission seam on the --manual path: any non-Jev evidence source is refused.
MANUAL_EXCEPTION_LAUNCH = '''import sys
sys.path.insert(0, sys.argv[2])
import run_task

run_task.route.admission = lambda task, tool, rt_dir=None: ([], {
    "source": "human-exception", "requirementsHash": "0" * 64,
    "required": {"effort": "max", "complexity": 2.0}, "reason": "patched admission"})
raise SystemExit(run_task.cmd_launch(sys.argv[1], None, True, None))
'''


class RoutingAdmissionTests(unittest.TestCase):
    """T-076: the launcher gates every attempt (direct, --manual, retry) on the persisted routing
    assessment via route.admission - live disposable launches, a fake devin CLI, no TypeSafe call."""

    def setUp(self):
        test_endcheck.WorktreeCopyTests.setUp(self)  # temp repo root "p" + worktree self.wt on t-001-probe
        self.flow = self.root / ".agentflow"
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("AGENTFLOW_")}
        self.env.update(AGENTFLOW_PYTHON=sys.executable, PYTHONUTF8="1",
                        AGENTFLOW_MACHINE_STATE_DIR=str(Path(self.tmp.name) / "machine"),
                        AGENTFLOW_DEVIN_MODEL_PROBE="on")  # opt into the built-in audited inference probe
        self.env["PATH"] = str(Path(sys.executable).parent) + os.pathsep + self.env["PATH"]
        self.env.update(GIT_AUTHOR_NAME="test", GIT_AUTHOR_EMAIL="test@example.invalid",
                        GIT_COMMITTER_NAME="test", GIT_COMMITTER_EMAIL="test@example.invalid")
        self.tool("ledger.py", "add", "T-001", "--title", "Probe", "--stage", "1",
                  "--role", "developer", "--tool", "devin", "--status", "ready")
        self.rt_dir = self.flow / "tasks" / ".runtime"
        self.rt_file = self.rt_dir / "T-001.json"
        self.route_file = self.rt_dir / "T-001.route.json"
        self.route_file.unlink(missing_ok=True)  # this class writes every assessment explicitly
        self.task_file = self.flow / "tasks" / "T-001-probe.md"
        (self.flow / "docs").mkdir(exist_ok=True)
        (self.flow / "docs" / "model-options.json").write_text(json.dumps({"options": {
            "devin-swe-2": {"tool": "devin",
                            "model_by_effort": {"medium": "swe-2-medium", "high": "swe-2-high",
                                                "max": "swe-2-max"},
                            "quota_group": "devin"}}}), encoding="utf-8")

    def tearDown(self):
        for _ in range(10):
            try:
                test_endcheck.WorktreeCopyTests.tearDown(self)
                return
            except OSError:
                time.sleep(0.5)

    def tool(self, name, *args):
        r = subprocess.run([sys.executable, str(self.flow / "tools" / name), *args],
                           cwd=self.root, env=self.env, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r

    def launch(self, *args, env=None, timeout=45):
        return subprocess.run([sys.executable, str(self.flow / "tools" / "run_task.py"), *args],
                              cwd=self.root, env={**self.env, **(env or {})},
                              capture_output=True, text=True, encoding="utf-8", errors="replace",
                              timeout=timeout)

    def attempt(self):
        return json.loads(self.rt_file.read_text(encoding="utf-8-sig"))["attempts"][-1]

    def wait_state(self, want, timeout=30):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            a = self.attempt()
            if a["status"] == want:
                return a
            time.sleep(0.2)
        self.fail(f"attempt did not reach '{want}': {self.attempt()}")

    def fake_devin(self, cmd, sh, probe="ok"):
        pc = {"ok": 'if "%~2"=="reply with the single word ok" (echo ok & exit /b 0)\r\n'}.get(probe, "")
        ps = {"ok": 'if [ "$2" = "reply with the single word ok" ]; then echo ok; exit 0; fi\n'}.get(probe, "")
        self.env["AGENTFLOW_DEVIN"] = str(fake_tool(self.tmp.name, "fake-devin", pc + cmd, ps + sh))

    def strip_exception(self):
        """Remove the fixture's human exception so the recorded assessment is the only way in."""
        self.task_file.write_text(
            self.task_file.read_text(encoding="utf-8")
            .replace("Routing exception: disposable test fixture\n", ""), encoding="utf-8")

    def record(self, **kw):
        """Persist a requirements-bound assessment record for T-001 (the T-074 schema)."""
        self.rt_dir.mkdir(exist_ok=True)
        rec = {"event": "assessment", "schemaVersion": 1, "task": "T-001", "source": "jev",
               "at": "2026-10-18T00:00:00Z", "band": "high", "status": "ok",
               "requestId": "req_fixture",
               "requirementsHash": gate.requirements_hash(self.task_file.read_text(encoding="utf-8")),
               "required": {"effort": "high", "complexity": 0.4},
               "selected": {"option": "devin-swe-2", "tool": "devin",
                            "model": "swe-2-high", "effort": None}}
        rec.update(kw)
        hist = json.loads(self.route_file.read_text(encoding="utf-8")) if self.route_file.exists() else []
        self.route_file.write_text(json.dumps(hist + [rec]), encoding="utf-8")

    def route_events(self):
        return json.loads(self.route_file.read_text(encoding="utf-8")) if self.route_file.exists() else []

    def test_missing_stale_and_failed_assessments_refuse_before_anything(self):
        self.strip_exception()
        for args in (("T-001", "devin"), ("T-001", "--manual")):
            with self.subTest(args=args):
                r = self.launch(*args)
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("routing admission refused", r.stdout + r.stderr)
                self.assertIn("no recorded routing assessment", r.stdout + r.stderr)
                self.assertFalse(self.rt_file.exists())
        self.assertIn("ready", self.tool("ledger.py", "show", "T-001").stdout)  # no attempt acquired
        self.record(status="failed", error="no TypeSafe key")
        r = self.launch("T-001", "--manual")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("'failed'", r.stdout + r.stderr)
        self.record(requirementsHash="0" * 64)  # an assessment against another contract is stale
        r = self.launch("T-001", "--manual")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("stale", r.stdout + r.stderr)
        self.record(requestId=None)  # 'ok' but without TypeSafe provenance: invalid evidence (T-194)
        r = self.launch("T-001", "--manual")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("provenance", r.stdout + r.stderr)
        self.assertFalse(self.rt_file.exists())

    def test_env_override_downgrade_is_refused_on_launch_and_retry(self):
        """I-02: AGENTFLOW_<TOOL>_ARGS cannot lower the resolved model below the recorded requirement -
        a retry goes through the identical admission check."""
        self.strip_exception()
        self.record()  # requirement is effort >= high; the header names no model
        env = {"AGENTFLOW_DEVIN_ARGS": "--model swe-2-medium"}
        for _ in range(2):
            r = self.launch("T-001", "devin", env=env)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("below the recorded requirement", r.stdout + r.stderr)
        self.assertFalse(self.rt_file.exists())      # nothing spawned, nothing leased
        # an adequate retry passes the same gate and records the admission
        self.fake_devin('if "%~1"=="auth" (echo ok & exit /b 0)\r\nexit /b 0', 'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\nexit 0')
        r = self.launch("T-001", "devin", env={"AGENTFLOW_DEVIN_ARGS": "--model swe-2-high"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.wait_state("exited")
        admitted = [e for e in self.route_events() if e.get("event") == "admission"]
        self.assertEqual(len(admitted), 1, "only the admitted attempt is recorded")
        self.assertEqual(admitted[0]["admitted"]["model"], "swe-2-high")

    def test_adequate_assessed_selection_is_admitted_and_recorded(self):
        self.strip_exception()
        self.task_file.write_text(self.task_file.read_text(encoding="utf-8")
                                  .replace("Tool: devin", "Tool: devin\nModel: swe-2-high"),
                                  encoding="utf-8")
        self.record()
        self.fake_devin('if "%~1"=="auth" (echo ok & exit /b 0)\r\nexit /b 0', 'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\nexit 0')
        r = self.launch("T-001", "devin")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        a = self.wait_state("exited")
        self.assertEqual(a["requestedModel"], "swe-2-high")
        last = self.route_events()[-1]
        self.assertEqual((last["event"], last["source"]), ("admission", "jev"))
        self.assertEqual(last["admitted"]["option"], "devin-swe-2")
        self.assertEqual(last["admitted"]["tier"], "high")
        self.assertFalse(last["deviation"], "the launch matches the recorded selection")
        self.assertNotIn("reason", last)  # jev evidence, not a human override

    def codex_assessment(self, model_header=True):
        """Repurpose the disposable task as a codex launch with a matching ok effort>=high assessment."""
        self.strip_exception()
        header = "Tool: codex\nModel: gpt-6.1-sol" if model_header else "Tool: codex"
        self.task_file.write_text(self.task_file.read_text(encoding="utf-8")
                                  .replace("Tool: devin", header), encoding="utf-8")
        self.tool("ledger.py", "set", "T-001", "--tool", "codex")
        (self.flow / "docs" / "model-options.json").write_text(json.dumps({"options": {
            "codex-sol": {"tool": "codex", "model": "gpt-6.1-sol",
                          "efforts": ["low", "medium", "high", "xhigh"],
                          "default_effort": "high", "quota_group": "codex"},
            "codex-mini": {"tool": "codex", "model": "gpt-6.1-mini",
                           "efforts": ["low", "medium"], "default_effort": "medium",
                           "quota_group": "codex"}}}), encoding="utf-8")
        self.record(selected={"option": "codex-sol", "tool": "codex",
                              "model": "gpt-6.1-sol", "effort": "high"})
        self.env["AGENTFLOW_CODEX"] = str(fake_tool(
            self.tmp.name, "fake-codex",
            'if "%~1"=="login" (echo ok & exit /b 0)\r\n'
            'if "%~5"=="reply with the single word ok" (echo ok & exit /b 0)\r\nexit /b 0',
            'if [ "$1" = "login" ]; then echo ok; exit 0; fi\n'
            'if [ "$5" = "reply with the single word ok" ]; then echo ok; exit 0; fi\nexit 0'))
        self.env["AGENTFLOW_CODEX_MODEL_PROBE"] = "on"

    def test_codex_config_alias_effort_downgrade_is_refused(self):
        """T-087/D-01: every documented Codex effort override spelling feeds admission, not only `-c`
        (the T-086 probe: `--config model_reasoning_effort=low` started a worker the `-c` form refused)."""
        self.codex_assessment()
        for flags in ("-c model_reasoning_effort=low",
                      "--config model_reasoning_effort=low",
                      "--config=model_reasoning_effort=low",
                      "--config x=1 -c model_reasoning_effort=low"):  # other keys do not corrupt parsing
            with self.subTest(flags=flags):
                r = self.launch("T-001", "codex", env={"AGENTFLOW_CODEX_ARGS": flags})
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("below the recorded requirement", r.stdout + r.stderr)
                self.assertFalse(self.rt_file.exists())   # refused before CLI, lease or spawn

    def test_codex_config_alias_adequate_is_admitted_and_recorded(self):
        """An adequate `--config` effort is admitted and the event records the resolved env identity
        (xhigh proves the value came from the alias, not the option's default_effort high)."""
        self.codex_assessment()
        r = self.launch("T-001", "codex",
                        env={"AGENTFLOW_CODEX_ARGS": "--config x=1 --config model_reasoning_effort=xhigh"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.wait_state("exited")
        admitted = [e for e in self.route_events() if e.get("event") == "admission"]
        self.assertEqual(len(admitted), 1)
        self.assertEqual((admitted[0]["admitted"]["model"], admitted[0]["admitted"]["effort"],
                          admitted[0]["admitted"]["tier"]), ("gpt-6.1-sol", "xhigh", "xhigh"))

    def test_codex_config_alias_model_downgrade_is_refused(self):
        """The `model` config key feeds the same admission: each spelling that resolves to the weaker
        option is refused; an adequate `--config model=` is admitted and is the probed identity."""
        self.codex_assessment(model_header=False)
        for flags in ("-c model=gpt-6.1-mini",
                      "--config model=gpt-6.1-mini",
                      "--config=model=gpt-6.1-mini"):
            with self.subTest(flags=flags):
                r = self.launch("T-001", "codex", env={"AGENTFLOW_CODEX_ARGS": flags})
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("below the recorded requirement", r.stdout + r.stderr)
                self.assertFalse(self.rt_file.exists())
        r = self.launch("T-001", "codex",
                        env={"AGENTFLOW_CODEX_ARGS": "--config model=gpt-6.1-sol -c model_reasoning_effort=high"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        a = self.wait_state("exited")
        self.assertEqual(a["resourceCheck"]["model"], "gpt-6.1-sol")  # selected_model saw the alias
        last = self.route_events()[-1]
        self.assertEqual(last["admitted"]["model"], "gpt-6.1-sol")

    def test_codex_repeated_config_last_wins_refusal_and_admission(self):
        """T-089/G-02 (the T-088 F-01 probe): repeated supported config overrides resolve to the LAST
        value - the one Codex's ordered override layer applies - so high-then-low is refused at >=high
        before CLI/lease/spawn, and the same final low is what a >=low requirement admits and records."""
        self.codex_assessment()  # requirement effort >= high, header names Model but no effort
        for flags in ("--config model_reasoning_effort=high --config=model_reasoning_effort=low",
                      "-c model_reasoning_effort=high -c model_reasoning_effort=low"):
            with self.subTest(flags=flags):
                r = self.launch("T-001", "codex", env={"AGENTFLOW_CODEX_ARGS": flags})
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("below the recorded requirement", r.stdout + r.stderr)
                self.assertFalse(self.rt_file.exists())   # refused before CLI, lease or spawn
        self.record(required={"effort": "low", "complexity": 0.4})
        r = self.launch("T-001", "codex",
                        env={"AGENTFLOW_CODEX_ARGS":
                             "--config model_reasoning_effort=high --config=model_reasoning_effort=low"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.wait_state("exited")
        admitted = [e for e in self.route_events() if e.get("event") == "admission"]
        self.assertEqual(len(admitted), 1)
        self.assertEqual((admitted[0]["admitted"]["effort"], admitted[0]["admitted"]["tier"]),
                         ("low", "low"), "the admitted identity equals the effective outgoing argv")

    def test_config_keys_are_not_interpreted_for_other_tools(self):
        """T-089/G-03: --config/-c are Codex spellings - in AGENTFLOW_DEVIN_ARGS they are ordinary
        argv tokens: not read as a downgrade, passed to the worker verbatim, never dropped."""
        self.strip_exception()
        self.task_file.write_text(self.task_file.read_text(encoding="utf-8")
                                  .replace("Tool: devin", "Tool: devin\nModel: swe-2-high"),
                                  encoding="utf-8")
        self.record()
        self.fake_devin('if "%~1"=="auth" (echo ok & exit /b 0)\r\nexit /b 0',
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\nexit 0')
        r = self.launch("T-001", "devin", env={"AGENTFLOW_DEVIN_ARGS":
                                             "--config model=swe-2-medium "
                                             "--config model_reasoning_effort=low"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)   # the tokens admit nothing
        a = self.wait_state("exited")
        last = self.route_events()[-1]
        self.assertEqual(last["admitted"]["model"], "swe-2-high")   # the header, not a token value
        self.assertEqual(a["launch"]["argv"].count("<env arg>"), 4)  # all four tokens reached argv

    def test_exception_line_is_a_recorded_note_never_admission_evidence(self):
        """T-194: 'Routing exception:' cannot mint evidence. The fixture's line alone refuses and is
        named in the refusal; with usable Jev evidence the same launch is admitted on it and the
        note is recorded alongside - auditable, never the admission's source."""
        # The fixture task carries 'Routing exception: disposable test fixture' and no assessment exists.
        r = self.launch("T-001", "--manual")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("routing admission refused", r.stdout + r.stderr)
        self.assertIn("explanatory note", r.stdout + r.stderr)
        self.assertFalse(self.rt_file.exists())
        self.record()
        r = self.launch("T-001", "--manual")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        last = self.route_events()[-1]
        self.assertEqual((last["event"], last["source"]), ("admission", "jev"))
        self.assertEqual(last["routingException"], "disposable test fixture")
        self.assertNotIn("overrode", last)  # nothing was overridden - the evidence admitted
        self.assertEqual(self.launch("T-001", "--mark-finished").returncode, 0)

    def test_retired_stage9_exception_entry_cannot_launch(self):
        """T-281: the archived Stage 9 exception entry stage9-human-launch.py (verbatim in
        STAGE9_HUMAN_LAUNCH, one flow-dir line adapted to this fixture's layout) patched
        route.admission to mint 'human-exception' evidence for a Stage 9 devin swe-2-max task.
        Invoking it today - and the same patched seam on the --manual path - is refused at the
        launch boundary: only Jev-sourced evidence admits, no attempt is created, and the event
        the entry writes stays readable in the route record as audit data."""
        # Put the fixture inside the entry's retired window (Stage 9, developer, devin swe-2-max)
        # and give the catalogue a swe-2-max option so its own identity check passes.
        self.task_file.write_text(self.task_file.read_text(encoding="utf-8")
                                  .replace("Stage: 1", "Stage: 9")
                                  .replace("Tool: devin", "Tool: devin\nModel: swe-2-max"),
                                  encoding="utf-8")
        opts = json.loads((self.flow / "docs" / "model-options.json").read_text(encoding="utf-8"))
        opts["options"]["devin-max"] = {"tool": "devin", "model": "swe-2-max", "tier": "max"}
        (self.flow / "docs" / "model-options.json").write_text(json.dumps(opts), encoding="utf-8")
        drivers = []
        entry = self.rt_dir / "stage9-human-launch.py"
        entry.write_text(STAGE9_HUMAN_LAUNCH.replace("__FLOW__", self.flow.name), encoding="utf-8")
        drivers.append([sys.executable, str(entry), "T-001"])
        manual = self.rt_dir / "manual-exception-launch.py"
        manual.write_text(MANUAL_EXCEPTION_LAUNCH, encoding="utf-8")
        drivers.append([sys.executable, str(manual), "T-001", str(self.flow / "tools")])
        for argv in drivers:
            with self.subTest(driver=Path(argv[1]).name):
                r = subprocess.run(argv, cwd=self.root, env=self.env, capture_output=True, text=True,
                                   encoding="utf-8", errors="replace")
                self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertIn("human-exception", r.stdout + r.stderr)
                self.assertIn("cannot launch a worker", r.stdout + r.stderr)
                self.assertFalse(self.rt_file.exists())
        # the entry's minted event stays in the route record as audit data; no admission was recorded
        events = self.route_events()
        self.assertEqual((events[-1]["event"], events[-1]["source"]), ("human-exception", "human-exception"))
        self.assertFalse(any(e["event"] == "admission" for e in events))

    def flags(self, **kw):
        state = {"platforms": {}, "models": {}, "providers": {}, **kw}
        state_dir = self.flow / "state"
        state_dir.mkdir(exist_ok=True)
        (state_dir / "project-models.json").write_text(json.dumps(state), encoding="utf-8")

    def test_project_flags_refuse_and_admit_launch_identically(self):
        """T-248 U-01/U-02/U-04: launch applies the same project admission policy chat and
        routing enforce - a deactivated model or platform is refused before CLI, lease or
        spawn; under the identical flags the Jev backup check gives the identical verdict."""
        self.strip_exception()
        self.task_file.write_text(self.task_file.read_text(encoding="utf-8")
                                  .replace("Tool: devin", "Tool: devin\nModel: swe-2-high"),
                                  encoding="utf-8")
        self.record()
        self.flags(models={"devin": {"swe-2-high": {"enabled": False}}})
        for state in ({"platforms": {}, "models": {"devin": {"swe-2-high": {"enabled": False}}},
                       "providers": {}},
                      {"platforms": {"devin": {"enabled": False}}, "models": {}, "providers": {}}):
            with self.subTest(state=state), \
                    patch.object(run_task.route, "project_state", return_value=state), \
                    patch.object(run_task.route.machine_capacity, "limit_until",
                                 return_value=None), \
                    patch.dict(os.environ, {"AGENTFLOW_DEVIN_ARGS": ""}):
                ok, why = run_task.route.backup_ok("T-001", "devin", "swe-2-high", None,
                                                   rt_dir=self.rt_dir)
            self.assertFalse(ok, "the backup check refuses what launch refuses")
            self.assertIn("deactivated", why)
            self.flags(**{k: v for k, v in state.items() if v})
            r = self.launch("T-001", "devin")
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("deactivated", r.stdout + r.stderr)
            self.assertFalse(self.rt_file.exists())
        # under clean flags the identical verdict is admission: the Jev backup stays usable
        with patch.object(run_task.route, "project_state",
                          return_value={"platforms": {}, "models": {}, "providers": {}}), \
                patch.object(run_task.route.machine_capacity, "limit_until", return_value=None), \
                patch.dict(os.environ, {"AGENTFLOW_DEVIN_ARGS": ""}):
            ok, why = run_task.route.backup_ok("T-001", "devin", "swe-2-high", None,
                                               rt_dir=self.rt_dir)
        self.assertTrue(ok, why)

    def test_project_activated_model_launch_proceeds(self):
        """T-248 U-03: allowed models keep working - an activated model passes the flag
        check, the resource probe and the launch."""
        self.strip_exception()
        self.task_file.write_text(self.task_file.read_text(encoding="utf-8")
                                  .replace("Tool: devin", "Tool: devin\nModel: swe-2-high"),
                                  encoding="utf-8")
        self.record()
        self.flags(models={"devin": {"swe-2-high": {"enabled": True}}})
        self.fake_devin('if "%~1"=="auth" (echo ok & exit /b 0)\r\nexit /b 0',
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\nexit 0')
        r = self.launch("T-001", "devin")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.wait_state("exited")

    def test_project_flags_bind_the_resolved_cli_default(self):
        """T-248 R-02 residual: a launch whose empty Model line resolves to the
        catalogue-declared CLI default is refused when the project deactivated
        that model - before the CLI is touched, a lease taken or a worker spawned."""
        self.strip_exception()
        (self.flow / "docs" / "model-options.json").write_text(json.dumps({"options": {
            "devin": {"tool": "devin", "model": "swe-2-high", "tier": "high"}}}),
            encoding="utf-8")
        self.record()
        self.flags(models={"devin": {"swe-2-high": {"enabled": False}}})
        r = self.launch("T-001", "devin")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("swe-2-high", r.stdout + r.stderr)
        self.assertIn("deactivated", r.stdout + r.stderr)
        self.assertFalse(self.rt_file.exists())
        self.flags(models={})
        self.fake_devin('if "%~1"=="auth" (echo ok & exit /b 0)\r\nexit /b 0',
                        'if [ "$1" = "auth" ]; then echo ok; exit 0; fi\nexit 0')
        r = self.launch("T-001", "devin")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.wait_state("exited")


def clean_tool_args(**update):
    """Deterministic AGENTFLOW_<TOOL>_ARGS: clear the machine's real values, then apply the test's."""
    cleared = {f"AGENTFLOW_{t.upper()}_ARGS": "" for t in ("codex", "claude", "agy", "devin")}
    cleared.update(update)
    return patch.dict(os.environ, cleared)


class ArgvParityTests(unittest.TestCase):
    """Model/effort flag building: the task's Model line wins over machine defaults (regression: a duplicate
    --model made Devin exit). Pure functions, no repo needed."""

    def args(self, tool, model=None, effort=None, env_args=None):
        with clean_tool_args(**({f"AGENTFLOW_{tool.upper()}_ARGS": env_args} if env_args else {})):
            return run_task.tool_argv(tool, "developer", "<prompt>", model, effort)

    def test_task_model_replaces_machine_default(self):
        a = self.args("devin", "swe-2-max", env_args="--model swe-2-high --foo bar")
        self.assertEqual(a.count("--model"), 1)
        tail = a[a.index("--foo"):]
        self.assertEqual(tail, ["--foo", "bar", "--model", "swe-2-max"])

    def test_machine_default_stays_without_task_model(self):
        a = self.args("devin", env_args="--model swe-2-high")
        self.assertEqual(a[-2:], ["--model", "swe-2-high"])

    def test_codex_effort_from_task_wins(self):
        with clean_tool_args(AGENTFLOW_CODEX_ARGS="-c model_reasoning_effort=xhigh -c x=1"):
            a = run_task.tool_argv("codex", "developer", "<p>", "gpt-6.1-sol", "medium")
        self.assertNotIn("model_reasoning_effort=xhigh", a)
        self.assertEqual(a, ["exec", "-m", "gpt-6.1-sol", "-c", "model_reasoning_effort=medium",
                             "-c", "x=1", "--sandbox", "danger-full-access", "<p>"])

    def test_codex_default_effort_kept_without_task_effort(self):
        with clean_tool_args(AGENTFLOW_CODEX_ARGS="-c model_reasoning_effort=xhigh"):
            a = run_task.tool_argv("codex", "developer", "<p>", None, None)
        self.assertIn("model_reasoning_effort=xhigh", a)

    def test_codex_config_alias_forms_are_filtered_when_task_wins(self):
        """T-087: the task's Model/effort wins over every documented Codex override spelling in the
        real argv - the same forms route.env_selected feeds to admission."""
        with clean_tool_args(AGENTFLOW_CODEX_ARGS="--config model_reasoning_effort=low "
                                                  "--config=model=gpt-6.1-mini -c model=gpt-6.1-mini -c x=1"):
            a = run_task.tool_argv("codex", "developer", "<p>", "gpt-6.1-sol", "high")
        self.assertEqual(a, ["exec", "-m", "gpt-6.1-sol", "-c", "model_reasoning_effort=high",
                             "-c", "x=1", "--sandbox", "danger-full-access", "<p>"])

    def test_selected_model_reads_codex_config_alias(self):
        """selected_model resolves the env `model` config key in every spelling (the probed identity)."""
        for args in ("-c model=gpt-6.1-sol", "--config model=gpt-6.1-sol",
                     '--config=model="gpt-6.1-sol"'):   # the value parses as TOML - quotes are syntax
            with self.subTest(args=args), clean_tool_args(AGENTFLOW_CODEX_ARGS=args):
                self.assertEqual(run_task.selected_model("codex", None), "gpt-6.1-sol")

    def test_selected_model_codex_repeated_config_last_wins(self):
        """T-089/G-02: the last `model=` config key is the model Codex runs; the dedicated
        -m flag layer outranks -c keys regardless of argv position."""
        with clean_tool_args(AGENTFLOW_CODEX_ARGS="--config model=gpt-6.1-mini "
                                                  "--config model=gpt-6.1-sol"):
            self.assertEqual(run_task.selected_model("codex", None), "gpt-6.1-sol")
        with clean_tool_args(AGENTFLOW_CODEX_ARGS="-m gpt-6.1-sol -c model=gpt-6.1-mini"):
            self.assertEqual(run_task.selected_model("codex", None), "gpt-6.1-sol")

    def test_config_alias_preserved_for_non_codex_tools(self):
        """T-089/G-03: for other tools --config tokens are never read as overrides and never
        silently dropped - they reach the worker argv verbatim even when the task's Model wins."""
        for tool in ("devin", "claude", "agy"):
            with self.subTest(tool=tool), \
                    clean_tool_args(**{f"AGENTFLOW_{tool.upper()}_ARGS":
                                       "--config model=gpt-6.1-mini"}):
                self.assertIsNone(run_task.selected_model(tool, None))
                a = run_task.tool_argv(tool, "developer", "<p>", "header-model", None)
            self.assertEqual(a[-4:], ["--config", "model=gpt-6.1-mini",
                                      "--model", "header-model"])

    def test_claude_and_agy_model_effort(self):
        with clean_tool_args(AGENTFLOW_CLAUDE_ARGS="--effort medium"):
            a = run_task.tool_argv("claude", "developer", "<p>", "opus", "xhigh")
        self.assertEqual(a[-4:], ["--model", "opus", "--effort", "xhigh"])
        with clean_tool_args(AGENTFLOW_AGY_ARGS="--effort low"):
            a = run_task.tool_argv("agy", "developer", "<p>", "m1", "high")
        self.assertEqual(a[-4:], ["--model", "m1", "--effort", "high"])

    def test_tester_argv_matches_the_matrix(self):
        with clean_tool_args():
            self.assertEqual(run_task.tool_argv("claude", "tester", "<p>", None, None)[:3],
                             ["-p", "<p>", "--allowedTools"])
            agy = run_task.tool_argv("agy", "tester", "<p>", None, None)
            self.assertEqual(agy, ["-p", "<p>", "--output-format", "stream-json"])
            self.assertNotIn("-i", agy)  # regression: interactive agy hung a Tester attempt
            self.assertFalse(any("dangerous" in a for a in agy))
            self.assertEqual(run_task.tool_argv("codex", "tester", "<p>", None, None)[1:4],
                             ["--sandbox", "workspace-write", "--add-dir"])


class SplitArgsTests(unittest.TestCase):
    """T-252/F09a: env-provided argument strings honor shell-style quoting - '...'/"..." group into
    ONE argv element and no shell interpolation ever happens - while quote-free input still splits
    exactly like str.split() and unbalanced quoting is a diagnosable ValueError, never a silent
    mis-split. Pure functions, no repo needed."""

    def test_quoted_path_stays_one_element(self):
        cases = [('--profile "C:\\My Tools\\x" --flag v', ["--profile", "C:\\My Tools\\x", "--flag", "v"]),
                 ("--profile 'C:\\My Tools\\x' --flag v", ["--profile", "C:\\My Tools\\x", "--flag", "v"]),
                 ('--dir "/tmp/a b/c" --flag v', ["--dir", "/tmp/a b/c", "--flag", "v"]),
                 ("--dir '/tmp/a b/c'", ["--dir", "/tmp/a b/c"]),
                 ('--x "" --y', ["--x", "", "--y"]),          # an empty quoted section is one element
                 ("a'b'c", ["abc"]),                         # quoting groups mid-token, POSIX-style
                 ('--say "a \'b\' c"', ["--say", "a 'b' c"])]
        for s, want in cases:
            with self.subTest(s=s):
                self.assertEqual(run_task.split_args(s), want)

    def test_windows_and_posix_paths_keep_their_backslashes(self):
        """Inside "..." a backslash escapes only " or \\; inside '...' nothing escapes; unquoted it
        is always literal - so both path spellings survive verbatim."""
        cases = [(r'--p "C:\a b\c"', ["--p", r"C:\a b\c"]),
                 (r"--p 'C:\a b\c'", ["--p", r"C:\a b\c"]),
                 (r'--p "C:\dir\\"', ["--p", "C:\\dir\\"]),   # \\ escapes to one trailing backslash
                 (r'--p "a\"b"', ["--p", 'a"b']),             # \" embeds a literal quote
                 ('--p C:\\a\\b', ["--p", "C:\\a\\b"]),       # unquoted: backslashes always literal
                 ('--p C:\\dir\\', ["--p", "C:\\dir\\"]),     # even a trailing one
                 ('--p /a/b/c --q /d e', ["--p", "/a/b/c", "--q", "/d", "e"])]
        for s, want in cases:
            with self.subTest(s=s):
                self.assertEqual(run_task.split_args(s), want)

    def test_no_metachar_is_interpolated(self):
        """No shell is ever involved: $, `, ;, |, &, () stay literal characters, exactly as the old
        .split() produced."""
        for s in ("--flag $(whoami) --flag `id` --flag $HOME", "--flag a;b --flag x|y --flag p&q",
                  "--flag (sub) --flag >out"):
            with self.subTest(s=s):
                self.assertEqual(run_task.split_args(s), s.split())

    def test_unquoted_input_splits_exactly_as_before(self):
        """Q-03: every quote-free string - flags, Windows paths, tabs, blank input - produces the
        identical tokens the old .strip().split() produced."""
        cases = ["--model swe-2-high --foo bar", "-c model_reasoning_effort=xhigh -c x=1",
                 "--effort high -m gpt-6.1-sol", "--add C:\\Tools\\z --profile D:\\a\\b", "a\tb",
                 "  leading  and   trailing  ", "", "   ", "--token s3cr3t --model machine-default",
                 "-c model=gpt-6.1-sol --config=x=1"]
        for s in cases:
            with self.subTest(s=s):
                self.assertEqual(run_task.split_args(s), s.split())

    def test_malformed_quoting_is_a_diagnosable_error(self):
        """Q-04: an unclosed quote raises a ValueError naming the env source; the (possibly secret)
        value itself is never echoed into the error."""
        for s in ('--profile "C:\\unclosed', "--flag 'unclosed", r'--x "a\"'):
            with self.subTest(s=s):
                with self.assertRaisesRegex(ValueError, "unterminated"):
                    run_task.split_args(s)
        with self.assertRaises(ValueError) as e:
            run_task.split_args('--tok s3cr3t "open', "AGENTFLOW_DEVIN_ARGS")
        self.assertIn("unterminated double-quoted string", str(e.exception))
        self.assertIn("AGENTFLOW_DEVIN_ARGS", str(e.exception))
        self.assertNotIn("s3cr3t", str(e.exception))
        self.assertNotIn("open", str(e.exception))

    def test_probe_override_split_names_its_variable(self):
        """The AGENTFLOW_<TOOL>_PROBE override goes through the same splitter: a malformed override
        is diagnosable there too, before any probe runs."""
        with patch.dict(os.environ, {"AGENTFLOW_DEVIN_PROBE": 'check "unclosed',
                                     "AGENTFLOW_DEVIN_MODEL_PROBE": "on"}, clear=True), \
                patch.object(run_task, "tool_exe", return_value="fake-cli"), \
                patch.object(run_task.shutil, "which", return_value="fake-cli"), \
                patch.object(run_task, "limit_until", return_value=None):
            with self.assertRaises(ValueError) as e:
                run_task.resource_check("devin", None)
        self.assertIn("AGENTFLOW_DEVIN_PROBE", str(e.exception))

    def test_quoted_env_args_reach_tool_argv_verbatim(self):
        """The filtered env args feed tool_argv: a quoted element reaches the worker argv intact even
        when the task's own Model line wins the model flag."""
        with clean_tool_args(AGENTFLOW_DEVIN_ARGS='--profile "C:\\My Tools\\x" --flag "a b" '
                                                '--model machine-default'):
            a = run_task.tool_argv("devin", "developer", "<p>", "swe-2-max", None)
        tail = a[a.index("--profile"):]
        self.assertEqual(tail, ["--profile", "C:\\My Tools\\x", "--flag", "a b",
                                "--model", "swe-2-max"])


if __name__ == "__main__":
    unittest.main()
