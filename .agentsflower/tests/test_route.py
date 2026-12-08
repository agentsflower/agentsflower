"""route.py against a local stand-in for the TypeSafe API: the real HTTP path, no network, no real key.
Request and answer shapes follow https://docs.typesafe.ai (api, choice, score, confidence)."""
import io
import json
import re
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from datetime import date, datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest.mock import patch

FLOW = Path(__file__).resolve().parents[1]
KEY = "test-key-never-printed"
TODAY = date.today()


def option(choice, confidence, probabilities):
    return {"type": "choice", "choice": choice, "confidence": confidence, "probabilities": probabilities}


def effort(choice="medium", confidence=0.95):
    return option(choice, confidence, {choice: 0.96, "high" if choice != "high" else "medium": 0.04})


def complexity(score, confidence=0.8):
    return {"type": "score", "score": score, "confidence": confidence,
            "probabilities": {"0": 0.1, "1": 0.3, "2": 0.6}, "legend": {"0": "Small", "1": "Moderate", "2": "Hard"}}


class Fake(BaseHTTPRequestHandler):
    answers = {}
    raw = None  # a literal response body, for top-level shapes the documented object cannot express
    status = 200
    seen = []

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        Fake.seen.append({"auth": self.headers.get("Authorization"), "body": body})
        if Fake.status != 200:
            data = json.dumps({"error": "rejected"}).encode()
        elif Fake.raw is not None:
            data = Fake.raw.encode()
        else:
            data = json.dumps({"model": "jev-1.13.0", "answers": Fake.answers,
                               "usage": {"input_tokens": 300, "output_tokens": 30}}).encode()
        self.send_response(Fake.status)
        self.send_header("x-typesafe-request-id", "req_test")
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


TASK = """# T-001: Probe

Role: developer
Tool: claude
Stage: 1
Depends on: none
Branch: t-001-probe
Worktree: W:/nowhere/t-001
Independent check: none - probe
Resume: none

## Goal

Add a settings switch.

## Allowed files

- `src/`

## Acceptance criteria

- [ ] The switch persists.

## Checks

- `git --version` - git runs

## Result
"""


class RouteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), Fake)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def setUp(self):
        Fake.seen.clear()
        Fake.status = 200
        Fake.raw = None
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "p"
        flow = self.root / ".agentflow"
        shutil.copytree(FLOW / "tools", flow / "tools", ignore=shutil.ignore_patterns("__pycache__"))
        (flow / "tasks").mkdir(parents=True)
        (flow / "state").mkdir()
        (flow / "docs").mkdir()
        (flow / "tasks" / "T-001-probe.md").write_text(TASK, encoding="utf-8")
        y, t = (TODAY - timedelta(days=1)).isoformat(), (TODAY + timedelta(days=1)).isoformat()
        (flow / "docs" / "model-options.json").write_text(json.dumps({"policy": "free first", "options": {
            "codex-max": {"tool": "codex", "model": "gpt-6.1-sol",
                          "efforts": ["low", "medium", "high", "xhigh", "max", "ultra"], "what": "long tasks",
                          "not_for": "tiny edits", "examples": ["rewrite the queue"]},
            "devin-high": {"tool": "devin", "model_by_effort": {"medium": "swe-2-medium", "high": "swe-2-high"},
                           "what": "most tasks", "max_complexity": 1,
                           "escalate_to": "devin-max"},
            "devin-max": {"tool": "devin", "model_by_effort": {"high": "swe-2-high", "max": "swe-2-max"},
                          "what": "hardest tasks"},
            "devin-old": {"tool": "devin", "model": "swe-1", "what": "expired", "until": y},
            "agy-later": {"tool": "agy", "what": "quota back", "from": t},
            "claude-x": {"tool": "claude", "describe": "architecture (old describe field)", "roles": ["developer"]}}}),
            encoding="utf-8")
        subprocess.run([sys.executable, flow / "tools" / "ledger.py", "add", "T-001", "--title", "Probe", "--stage", "1",
                        "--role", "developer", "--tool", "claude"], check=True, capture_output=True)

    def tearDown(self):
        self.tmp.cleanup()

    def route(self, *args, key=True):
        # Hermetic: the machine's real TYPESAFE_/AGENTFLOW_* exports (CLI paths, capacity caps, dispatcher
        # mode, key files) must never reach route.py or the registry it consults.
        env = {k: v for k, v in os.environ.items()
               if not k.startswith(("TYPESAFE_", "AGENTFLOW_"))}
        env["TYPESAFE_BASE_URL"] = f"http://127.0.0.1:{self.server.server_port}"
        env["AGENTFLOW_MACHINE_STATE_DIR"] = self.tmp.name
        env["AGENTFLOW_ROUTE_ASSUME_CLI_AVAILABLE"] = "1"
        if key:
            env["TYPESAFE_API_KEY"] = KEY
        return subprocess.run([sys.executable, "-X", "utf8", self.root / ".agentflow" / "tools" / "route.py", *args],
                              capture_output=True, text=True, encoding="utf-8", env=env)

    def task(self):
        return (self.root / ".agentflow" / "tasks" / "T-001-probe.md").read_text(encoding="utf-8")

    def log(self):
        return json.loads((self.root / ".agentflow" / "tasks" / ".runtime" / "T-001.route.json").read_text(encoding="utf-8"))

    def test_request_follows_the_documented_shape(self):
        Fake.answers = {"option": option("codex-max", 0.95, {"codex-max": 0.96, "claude-x": 0.04}),
                        "effort": effort("xhigh"), "complexity": complexity(0.4)}
        r = self.route("T-001")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn(KEY, r.stdout + r.stderr)
        self.assertEqual(len(Fake.seen), 1, "the call reached the local stand-in, not the network")
        sent = Fake.seen[-1]
        self.assertEqual(sent["auth"], f"Bearer {KEY}")
        body = sent["body"]
        self.assertEqual(body["model"], "jev-1.13.0", "the Jev version is pinned")
        self.assertIsInstance(body["state"], dict, "state is an object with named fields")
        self.assertEqual(body["state"]["routing_date"], TODAY.isoformat())
        self.assertEqual(body["state"]["task"]["goal"], "Add a settings switch.")
        self.assertEqual(sorted(body["questions"]), ["complexity", "effort", "option"],
                         "three atomic questions are sent in one parallel request")
        self.assertEqual(body["questions"]["complexity"]["type"], "score")
        self.assertEqual(len(body["questions"]["complexity"]["criteria"]), 3)
        crit = body["questions"]["option"]["criteria"]
        self.assertEqual(sorted(crit), ["claude-x", "codex-max", "devin-high", "devin-max"],
                         "expired and not-yet-available options are left out")
        self.assertEqual(crit["codex-max"]["not_for"], "tiny edits")
        self.assertEqual(crit["codex-max"]["supported_efforts"],
                         ["low", "medium", "high", "xhigh", "max", "ultra"])
        self.assertEqual(crit["claude-x"]["what"], "architecture (old describe field)")
        self.assertEqual(body["questions"]["option"]["instructions"]["project_policy"], "free first")
        self.assertIn("300 in / 30 out tokens, request req_test", r.stdout)
        self.assertEqual(self.log()[-1]["requestId"], "req_test")

    def test_high_band_apply_writes_tool_and_model(self):
        Fake.answers = {"option": option("codex-max", 0.95, {"codex-max": 0.96, "claude-x": 0.04}),
                        "effort": effort("xhigh"), "complexity": complexity(0.4)}
        r = self.route("T-001", "--apply")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("Tool: codex\nModel: gpt-6.1-sol, effort=xhigh\n", self.task())
        # the task needs xhigh: claude tops out at medium, so the adequate devin-max is the backup
        self.assertIn("Backup Tool: devin\nBackup Model: swe-2-max\n", self.task())
        self.assertIn("| codex |", (self.root / ".agentflow" / "state" / "tasks.md").read_text(encoding="utf-8"))
        self.assertEqual(self.log()[-1]["backupChoice"], "devin-max")
        self.assertIn("claude-x", self.log()[-1]["inadequate"])

    def test_backup_is_highest_ranked_other_platform_with_model(self):
        Fake.answers = {"option": option("codex-max", 0.95,
                                           {"codex-max": 0.8, "devin-high": 0.15, "claude-x": 0.05}),
                        "effort": effort("high"), "complexity": complexity(0.4)}
        result = self.route("T-001", "--apply")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Backup Tool: devin\nBackup Model: swe-2-high\n", self.task())
        self.assertEqual(self.log()[-1]["backupProbability"], 0.15)

    def test_medium_band_is_shown_not_applied(self):
        Fake.answers = {"option": option("claude-x", 0.7, {"claude-x": 0.8, "codex-max": 0.2}),
                        "effort": effort(), "complexity": complexity(0.4)}
        before = self.task()
        r = self.route("T-001", "--apply")
        self.assertEqual(r.returncode, 4)
        self.assertIn("medium confidence", r.stdout)
        self.assertEqual(self.task(), before)

    def test_low_band_is_no_decision(self):
        Fake.answers = {"option": option("claude-x", 0.3, {"claude-x": 0.5, "codex-max": 0.5}),
                        "effort": effort(), "complexity": complexity(0.4)}
        before = self.task()
        r = self.route("T-001", "--apply")
        self.assertEqual(r.returncode, 3)
        self.assertEqual(self.task(), before)

    def test_hard_task_escalates_to_the_stronger_option(self):
        Fake.answers = {"option": option("devin-high", 0.95, {"devin-high": 0.96, "devin-max": 0.04}),
                        "effort": effort("xhigh"), "complexity": complexity(1.8)}
        r = self.route("T-001", "--apply")
        self.assertEqual(r.returncode, 4, r.stdout + r.stderr)
        self.assertIn("escalated to devin-max", r.stdout)
        rec = self.log()[-1]
        self.assertEqual((rec["jevChoice"], rec["choice"]), ("devin-high", "devin-max"))
        self.assertEqual(rec["band"], "medium",
                         "the escalated pick at 4% never borrows the inadequate pick's confidence")
        self.assertIn("not an automatic choice", rec["selectionReason"])
        self.assertEqual(rec["resolvedEffort"], "max")
        self.assertIsNone(rec["effort"], "Devin's concrete model id already contains the effort")
        r = self.route("T-001", "--confirm")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("Tool: devin\nModel: swe-2-max\n", self.task())

    def test_moderate_task_stays(self):
        Fake.answers = {"option": option("devin-high", 0.95, {"devin-high": 0.96, "devin-max": 0.04}),
                        "effort": effort("medium"), "complexity": complexity(1.2)}
        r = self.route("T-001")
        self.assertNotIn("escalated", r.stdout)
        self.assertEqual(self.log()[-1]["choice"], "devin-high")

    def test_effort_confidence_controls_the_overall_band(self):
        Fake.answers = {"option": option("codex-max", 0.96, {"codex-max": 0.97, "claude-x": 0.03}),
                        "effort": effort("high", 0.7), "complexity": complexity(1.2)}
        before = self.task()
        r = self.route("T-001", "--apply")
        self.assertEqual(r.returncode, 4)
        self.assertIn("overall 0.70 (medium)", r.stdout)
        self.assertEqual(self.task(), before)

    def test_no_key_and_api_errors_are_not_crashes(self):
        r = self.route("T-001", key=False)
        self.assertEqual(r.returncode, 3)
        self.assertIn("no TypeSafe key", r.stdout)
        self.assertEqual(Fake.seen, [])
        Fake.status = 422
        r = self.route("T-001")
        self.assertEqual(r.returncode, 3)
        self.assertIn("HTTP 422", r.stdout)
        self.assertIn("request req_test", r.stdout)

    def test_http200_malformed_top_level_is_a_persisted_failure(self):
        """T-254 J-01/J-02: an HTTP 200 whose top-level JSON is a list, null, a bare string or
        number, or an object without an 'answers' object persists a failed assessment with a
        diagnosable reason - never an uncaught TypeError/KeyError traceback."""
        for bad in ("[]", "null", '"text"', "7", '{"model": "jev-1.13.0"}'):
            with self.subTest(body=bad):
                Fake.raw = bad
                r = self.route("T-001")
                self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
                self.assertNotIn("Traceback", r.stdout + r.stderr)
                rec = self.log()[-1]
                self.assertEqual(rec["status"], "failed")
                self.assertIn("HTTP 200", rec["error"])

    def test_ask_rejects_non_object_bodies_via_the_injected_opener(self):
        """T-254 J-04: ask() through the injected opener - every malformed top-level shape is a
        NoDecision naming the HTTP 200 shape problem; the healthy body still parses."""
        sys.path.insert(0, str(FLOW / "tools"))
        import route  # noqa: E402

        class Resp:
            def __init__(self, payload):
                self._data = payload.encode()
                self.headers = {"x-typesafe-request-id": "req_shape"}

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def read(self):
                return self._data

        for bad in ("[]", "null", '"text"', "7", "{}", '{"answers": []}'):
            with self.subTest(body=bad):
                with self.assertRaises(route.NoDecision) as cm:
                    route.ask({}, {}, "k", "jev-x", opener=lambda req, timeout=None: Resp(bad))
                self.assertIn("HTTP 200", str(cm.exception))
        healthy = '{"model": "jev-1.13.0", "answers": {"option": {}}, "usage": {}}'
        answers, meta = route.ask({}, {}, "k", "jev-x", opener=lambda req, timeout=None: Resp(healthy))
        self.assertEqual(answers, {"option": {}})
        self.assertEqual(meta["requestId"], "req_shape")

    def test_started_task_is_not_rewritten(self):
        led = self.root / ".agentflow" / "tools" / "ledger.py"
        subprocess.run([sys.executable, led, "approve", "T-001"], check=True, capture_output=True)
        rt = self.root / ".agentflow" / "tasks" / ".runtime"
        rt.mkdir(parents=True, exist_ok=True)
        (rt / "T-001.json").write_text(json.dumps({"taskId": "T-001", "attempts": [
            {"n": 1, "status": "running", "manual": True}]}), encoding="utf-8")
        subprocess.run([sys.executable, led, "set", "T-001", "--status",
                        "in progress"], check=True, capture_output=True)
        Fake.answers = {"option": option("codex-max", 0.95, {"codex-max": 0.96}),
                        "effort": effort("medium"), "complexity": complexity(0.4)}
        before = self.task()
        r = self.route("T-001", "--apply")
        self.assertEqual(r.returncode, 3)
        self.assertEqual(self.task(), before)

    def test_route_log_is_written_atomically(self):
        """T-NNN.route.json goes through temp file + os.replace like every runtime record: a failed
        replace keeps the previous history and strands no temp file."""
        sys.path.insert(0, str(FLOW / "tools"))
        import route  # noqa: E402
        rt = self.root / ".agentflow" / "tasks" / ".runtime" / "T-001.route.json"
        # the shared module cache points route.FLOW_ROOT at the real .agentflow: aim it at the fixture
        with patch.object(route, "FLOW_ROOT", self.root / ".agentflow"):
            route._log("T-001", {"n": 1, "choice": "devin"})
            self.assertEqual(len(json.loads(rt.read_text(encoding="utf-8"))), 1)
            with patch.object(os, "replace", side_effect=OSError("locked")):
                with self.assertRaises(OSError):
                    route._log("T-001", {"n": 2, "choice": "codex"})
            self.assertEqual(len(json.loads(rt.read_text(encoding="utf-8"))), 1)  # the old history survived
            route._log("T-001", {"n": 2, "choice": "codex"})
            self.assertEqual(len(json.loads(rt.read_text(encoding="utf-8"))), 2)
            self.assertEqual(list(rt.parent.glob("*.tmp")), [])

    def test_instance_policy_prefers_devin_for_developer_and_tester(self):
        """I-05 (T-076): the instance routing policy implements the human's 2026-10-18 preference -
        Devin for development, fresh independent testing and orchestration - without lowering
        adequacy; the human's 2026-12-08 rule makes Devin-only strict and prefers free options
        among adequate ones."""
        sys.path.insert(0, str(FLOW / "tools"))
        import route  # noqa: E402
        cfg = json.loads((FLOW / "docs" / "model-options.json").read_text(encoding="utf-8"))
        policy = cfg.get("policy") or ""
        floor = cfg.get("floor") or {}
        self.assertEqual(floor.get("option"), "devin-swe-2.1")
        self.assertEqual(cfg["options"][floor["option"]]["tool"], "devin")
        self.assertEqual(cfg.get("prefer"), ["devin"])
        self.assertIn("fresh independent testing", policy)
        self.assertIn("orchestration", policy)
        self.assertIn("2026-12-08", policy, "the strict Devin-only rule is documented")
        self.assertNotIn("different tool", policy,
                         "no generic other-CLI preference may contradict the Devin preference")
        # selection itself: for both roles the Devin floor leads the adequate candidates
        today = TODAY.isoformat()
        required = {"effort": "high", "complexity": 0.4}
        for role in ("developer", "tester"):
            with self.subTest(role=role):
                avoid = "codex" if role == "tester" else None  # checked task ran on codex
                with patch.object(route.machine_capacity, "limit_until", return_value=None), \
                        patch.object(route, "cli_usable", return_value=True):
                    eligible, _ = route.eligibility(cfg["options"], role, avoid, today)
                cands = {n: o for n, o in eligible.items()
                         if route.adequate_reason(o, required) is None}
                self.assertIn("devin-swe-2.1", cands, f"{role}: the Devin floor option is adequate")
                order = route.admission_order(cands, cfg, {})
                self.assertEqual(order[0], "devin-swe-2.1",
                                 f"{role}: the recommended order leads with the free flagship")

    def test_no_two_routing_candidates_resolve_to_the_same_identity(self):
        """T-456 R-01/R-03 (the devin/devin-swe-2 tie that low-confidenced T-448/T-450/T-454):
        for every role and every effort tier, no two distinct routing-eligible options may
        resolve to the same (tool, concrete model, resolved tier) on the same quota group.
        The catalogue entries named after their tool ('devin', 'agy', ...) are CLI-default
        descriptors for quota/default resolution - never candidates - so 'devin' and
        'devin-swe-2' cannot both stand for swe-2-high at the high tier."""
        sys.path.insert(0, str(FLOW / "tools"))
        import route  # noqa: E402
        cfg = json.loads((FLOW / "docs" / "model-options.json").read_text(encoding="utf-8"))
        options = cfg["options"]
        roles = sorted({r for o in options.values() for r in o.get("roles", [])} or {"developer"})
        today = TODAY.isoformat()
        with patch.object(route.machine_capacity, "limit_until", return_value=None), \
                patch.object(route, "cli_usable", return_value=True):
            for role in roles:
                eligible, excluded = route.eligibility(options, role, None, today)
                self.assertNotIn("devin", eligible,
                                 f"{role}: the CLI-default descriptor is never a candidate")
                self.assertIn("not a routing candidate", excluded["devin"])
                for tier in route.EFFORT_ORDER:
                    seen = {}
                    for name, o in eligible.items():
                        if route.adequate_reason(o, {"effort": tier}) is not None:
                            continue
                        model, _flag, resolved = route.resolve_requirement(o, tier)
                        if model is None:
                            continue
                        key = (o.get("tool"), model, resolved, o.get("quota_group"))
                        self.assertNotIn(
                            key, seen,
                            f"{role}@{tier}: '{name}' and '{seen.get(key)}' resolve to the "
                            f"same identity {key} - a structural tie for Jev")
                        seen[key] = name
            for role in roles:
                for tier in route.EFFORT_ORDER:
                    res = route.shared_failover_candidates(cfg, tier, role=role, today=today)
                    seen = {}
                    for c in res["candidates"]:
                        key = (c["tool"], c["model"], c["resolved_tier"], c["quota_group"])
                        self.assertNotIn(
                            key, seen,
                            f"failover {role}@{tier}: '{c['option']}' and '{seen.get(key)}' "
                            f"resolve to the same identity {key}")
                        seen[key] = c["option"]
                    self.assertNotIn("devin", [c["option"] for c in res["candidates"]],
                                     "the reserve list shares the same exclusion")

    def test_routing_selects_devin_for_developer_and_tester_roles(self):
        """I-05 end-to-end: with the prefer/floor policy both roles land on the Devin option even when
        Jev ranks another CLI higher (the tester checks a task that ran on another tool)."""
        (self.root / ".agentflow" / "docs" / "model-options.json").write_text(json.dumps({
            "policy": "prefer devin", "jev_model": "jev-1.13.0",
            "floor": {"option": "devin-high", "effort": "high"}, "prefer": ["devin"],
            "options": {
                "devin-high": {"tool": "devin",
                               "model_by_effort": {"medium": "swe-2-medium", "high": "swe-2-high"},
                               "roles": ["developer", "tester"]},
                "codex-max": {"tool": "codex", "model": "gpt-6.1-sol",
                              "efforts": ["low", "medium", "high", "xhigh", "max", "ultra"],
                              "roles": ["developer", "tester"]},
                "claude-x": {"tool": "claude", "model": "sonnet",
                           "roles": ["developer", "tester"]}}}), encoding="utf-8")
        Fake.answers = {"option": option("codex-max", 0.95, {"codex-max": 0.9, "devin-high": 0.1}),
                        "effort": effort("high"), "complexity": complexity(0.4)}
        r = self.route("T-001")
        self.assertEqual(r.returncode, 4, r.stdout + r.stderr)
        rec = self.log()[-1]
        self.assertEqual((rec["role"], rec["choice"], rec["tool"]), ("developer", "devin-high", "devin"),
                         "developer selection: the Devin floor leads an adequate field")
        self.assertEqual(rec["band"], "medium",
                         "the 10% divergent pick is confirmed-not-automatic, not high")
        tester = TASK.replace("T-001", "T-002").replace("Role: developer", "Role: tester") \
            .replace("Tool: claude", "Tool: agy") \
            .replace("Depends on: none", "Depends on: T-001\nVerifies: T-001 @ " + "a" * 40)
        (self.root / ".agentflow" / "tasks" / "T-002-check.md").write_text(tester, encoding="utf-8")
        r = self.route("T-002")
        self.assertEqual(r.returncode, 4, r.stdout + r.stderr)
        rec = json.loads((self.root / ".agentflow" / "tasks" / ".runtime" / "T-002.route.json")
                         .read_text(encoding="utf-8"))[-1]
        self.assertEqual((rec["role"], rec["choice"], rec["tool"]), ("tester", "devin-high", "devin"),
                         "tester selection prefers Devin too when the checked task ran elsewhere")
        self.assertEqual(rec["band"], "medium")

    def test_tester_never_gets_the_developer_tool(self):
        sys.path.insert(0, str(self.root / ".agentflow" / "tools"))
        import route  # noqa: E402  (the copy's module, for the pure filter)
        opts = {"a": {"tool": "codex"}, "b": {"tool": "claude"}, "c": {"tool": "codex", "roles": ["developer"]}}
        # available() consults the live machine; pin both sides so the host's CLIs and holds cannot leak in
        with patch.object(route.machine_capacity, "limit_until", return_value=None), \
                patch.object(route, "cli_usable", return_value=True):
            self.assertEqual(sorted(route.available(opts, "tester", avoid_tool="claude")), ["a"])
            self.assertEqual(sorted(route.available({"x": {"tool": "claude"}}, "tester", avoid_tool="claude")), ["x"],
                             "the only option stays when nothing else is left")

    def flags(self, **kw):
        state = {"platforms": {}, "models": {}, "providers": {}, **kw}
        (self.root / ".agentflow" / "state" / "project-models.json").write_text(
            json.dumps(state), encoding="utf-8")

    def test_deactivated_platform_never_reaches_jev(self):
        """T-248 U-01/U-02: a project-deactivated platform is excluded before the Jev call,
        like a hold - routing refuses it exactly as launch and chat do under the same flags."""
        self.flags(platforms={"devin": {"enabled": False}})
        Fake.answers = {"option": option("codex-max", 0.95, {"codex-max": 0.9, "devin-high": 0.1}),
                        "effort": effort("high"), "complexity": complexity(0.4)}
        r = self.route("T-001", "--apply")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        rec = self.log()[-1]
        self.assertEqual(rec["choice"], "codex-max")
        self.assertIn("deactivated", rec["excluded"]["devin-high"])
        self.assertIn("deactivated", rec["excluded"]["devin-max"])
        crit = Fake.seen[-1]["body"]["questions"]["option"]["criteria"]
        self.assertEqual(sorted(crit), ["claude-x", "codex-max"],
                         "deactivated options are not offered to Jev")

    def test_deactivated_resolved_model_rotates_selection_and_backup(self):
        """T-248 U-02/U-03: a deactivated resolved model is refused at selection and can
        never become the Jev backup - the flag-clean adequate option wins both."""
        self.flags(models={"devin": {"swe-2-high": {"enabled": False}}})
        Fake.answers = {"option": option("codex-max", 0.95,
                                           {"codex-max": 0.95, "devin-high": 0.04, "devin-max": 0.01}),
                        "effort": effort("high"), "complexity": complexity(0.4)}
        r = self.route("T-001", "--apply")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        rec = self.log()[-1]
        self.assertEqual(rec["choice"], "codex-max",
                         "both devin options resolve to the deactivated swe-2-high at >=high")
        self.assertIn("deactivated", rec["adequateHeld"]["devin-high"])
        self.assertIn("deactivated", rec["adequateHeld"]["devin-max"])
        self.assertIsNone(rec["backup"], "no flag-clean different-tool candidate remains")
        self.assertIn("Tool: codex\nModel: gpt-6.1-sol", self.task())
        self.assertNotIn("Backup Tool:", self.task())


class ProjectAdmissionTests(unittest.TestCase):
    """T-248 U-01..U-03: project_model_admission is the one policy every entry enforces -
    routing selection excludes what the project deactivated or cannot execute, the
    resolved-identity filter keeps a deactivated model out of choice and backup, and
    backup_ok refuses exactly what launch and chat refuse under the same flags."""

    def setUp(self):
        sys.path.insert(0, str(FLOW / "tools"))
        import route  # noqa: E402
        import gate  # noqa: E402
        self.route, self.gate = route, gate
        self.tmp = tempfile.TemporaryDirectory()
        self.rt_dir = Path(self.tmp.name) / "rt"
        self.rt_dir.mkdir()
        rec = {"event": "assessment", "schemaVersion": 1, "task": "T-001", "source": "jev",
               "at": "2026-11-15T00:00:00Z", "band": "high", "status": "ok",
               "requestId": "req_fixture", "required": {"effort": "high", "complexity": 0.4},
               "selected": {"option": "devin-swe-2", "tool": "devin", "model": "swe-2-high"}}
        (self.rt_dir / "T-001.route.json").write_text(json.dumps([rec]), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def state(self, platforms=None, models=None, providers=None):
        return {"platforms": platforms or {}, "models": models or {}, "providers": providers or {}}

    def backup_ok(self, state, *args):
        # the hold registry and env overrides stay out of this pure policy check
        with patch.dict(os.environ, {"AGENTFLOW_DEVIN_ARGS": "", "AGENTFLOW_CODEX_ARGS": ""}), \
                patch.object(self.route, "project_state", return_value=state), \
                patch.object(self.route.machine_capacity, "limit_until", return_value=None):
            return self.route.backup_ok("T-001", *args, rt_dir=self.rt_dir)

    def test_shared_check_flags_and_backend(self):
        route = self.route
        st = self.state(platforms={"claude": {"enabled": False}},
                        models={"devin": {"swe-2-high": {"enabled": False}}},
                        providers={"prov": {"reachable": False},
                                   "live": {"reachable": True}})
        self.assertEqual(route.project_model_admission(st, "devin", "swe-2-high"),
                         (False, "model 'swe-2-high' on 'devin' is deactivated for this project"))
        self.assertEqual(route.project_model_admission(st, "claude", "opus"),
                         (False, "platform 'claude' is deactivated for this project"))
        self.assertEqual(route.project_model_admission(st, "bogus", "m"),
                         (False, "platform 'bogus' has no executable backend"))
        self.assertEqual(route.project_model_admission(st, "prov", "m"),
                         (False, "platform 'prov' has no executable backend"),
                         "a catalogue-only provider is not a supported backend")
        self.assertEqual(route.project_model_admission(st, "devin", "swe-2-max"), (True, ""))
        self.assertEqual(route.project_model_admission(st, "live", "m"), (True, ""),
                         "a provider whose last live probe succeeded is a supported backend")
        self.assertEqual(route.project_model_admission(st, "ollama", "qwen"), (True, ""),
                         "the local runtime is a managed backend")

    def test_routing_selection_excludes_deactivated_platform_and_model(self):
        route = self.route
        opts = {"devin-a": {"tool": "devin", "model": "m-a"},
                "devin-b": {"tool": "devin", "model": "m-b"},
                "codex-x": {"tool": "codex", "model": "gpt"},
                "prov": {"tool": "openrouter", "model": "x"}}
        st = self.state(platforms={"devin": {"enabled": False}},
                        models={"codex": {"gpt": {"enabled": False}}},
                        providers={})
        eligible, excluded = route.eligibility(opts, "developer", None, TODAY.isoformat(), state=st)
        self.assertEqual(eligible, {}, "every option is out: deactivated platform, model, no backend")
        self.assertIn("deactivated", excluded["devin-a"])
        self.assertIn("deactivated", excluded["devin-b"])
        self.assertIn("deactivated", excluded["codex-x"])
        self.assertIn("executable", excluded["prov"],
                      "a provider outside the supported-backend set is refused either way")

    def test_backup_ok_honors_project_flags(self):
        state = self.state(models={"devin": {"swe-2-high": {"enabled": False}}})
        ok, why = self.backup_ok(state, "devin", "swe-2-high", None)
        self.assertFalse(ok)
        self.assertIn("deactivated", why)
        ok, why = self.backup_ok(state, "devin", "swe-2-max", None)
        self.assertTrue(ok, why)
        state = self.state(platforms={"devin": {"enabled": False}})
        ok, why = self.backup_ok(state, "devin", "swe-2-max", None)
        self.assertFalse(ok)
        self.assertIn("deactivated", why)

    def test_admission_refuses_deactivated_and_unsupported_identities(self):
        """U-02/U-04: launch admission applies the flags through the same shared check
        the chat entry enforces - identical verdicts at both entries."""
        route, gate = self.route, self.gate
        task_file = Path(self.tmp.name) / "T-001-probe.md"
        task_file.write_text(TASK, encoding="utf-8")
        task = {"id": "T-001", "file": str(task_file),
                "role": "developer", "tool": "devin", "model": "swe-2-high", "effort": None}
        rec = dict(json.loads((self.rt_dir / "T-001.route.json").read_text(encoding="utf-8"))[0],
                   requirementsHash=gate.requirements_hash(task_file.read_text(encoding="utf-8")))
        (self.rt_dir / "T-001.route.json").write_text(json.dumps([rec]), encoding="utf-8")
        for state, want in (
            ({"models": {"devin": {"swe-2-high": {"enabled": False}}}}, "deactivated"),
            ({"platforms": {"devin": {"enabled": False}}}, "deactivated"),
        ):
            with self.subTest(state=state), \
                    patch.dict(os.environ, {"AGENTFLOW_DEVIN_ARGS": ""}), \
                    patch.object(route, "project_state",
                                 return_value={"platforms": {}, "providers": {}, **state}):
                problems, _ev = route.admission(task, "devin", rt_dir=self.rt_dir)
            self.assertTrue(problems)
            self.assertIn(want, problems[0])
        with patch.dict(os.environ, {"AGENTFLOW_DEVIN_ARGS": ""}), \
                patch.object(route, "project_state",
                             return_value=self.state()):
            problems, ev = route.admission(task, "devin", rt_dir=self.rt_dir)
        self.assertEqual(problems, [])
        self.assertEqual(ev["admitted"]["model"], "swe-2-high")

    def test_admission_binds_the_resolved_cli_default_model(self):
        """R-02 residual: an empty Model line runs the CLI's own default - the option
        named after the tool in model-options.json declares it, and the shared check
        must refuse a deactivated resolved default exactly as a named model, at a
        managed and a --manual launch alike."""
        route, gate = self.route, self.gate
        task_file = Path(self.tmp.name) / "T-001-probe.md"
        task_file.write_text(TASK, encoding="utf-8")
        task = {"id": "T-001", "file": str(task_file),
                "role": "developer", "tool": "devin", "model": "", "effort": None}
        rec = dict(json.loads((self.rt_dir / "T-001.route.json").read_text(encoding="utf-8"))[0],
                   requirementsHash=gate.requirements_hash(task_file.read_text(encoding="utf-8")))
        (self.rt_dir / "T-001.route.json").write_text(json.dumps([rec]), encoding="utf-8")

        def cli_default(tool, model=None, opts=None):
            # the option named after the tool declares the CLI's own default model
            if model is not None:
                return None, None
            return "devin", {"tool": "devin", "model": "default-m", "tier": "high"}

        st = {"platforms": {}, "providers": {},
              "models": {"devin": {"default-m": {"enabled": False}}}}
        for tool in ("devin", None):
            with self.subTest(tool=tool), \
                    patch.dict(os.environ, {"AGENTFLOW_DEVIN_ARGS": ""}), \
                    patch.object(route.quota_groups, "option_for", side_effect=cli_default), \
                    patch.object(route, "project_state", return_value=st):
                problems, _ev = route.admission(task, tool, rt_dir=self.rt_dir)
            self.assertTrue(problems)
            self.assertIn("deactivated", problems[0])
            self.assertIn("default-m", problems[0])
        with patch.dict(os.environ, {"AGENTFLOW_DEVIN_ARGS": ""}), \
                patch.object(route.quota_groups, "option_for", side_effect=cli_default), \
                patch.object(route, "project_state", return_value=self.state()):
            problems, _ev = route.admission(task, "devin", rt_dir=self.rt_dir)
        self.assertEqual(problems, [], "flag-clean flags admit the same resolved default")

    def test_cli_default_model_resolves_the_real_catalogue_defaults(self):
        """T-423 C-01: every managed CLI's tool-named option in the live catalogue
        declares the CLI's true internal default, so an empty Model line binds a
        checkable identity; a local runtime has no honest static default."""
        route = self.route
        self.assertEqual(route.cli_default_model("devin"), "swe-2-high")
        self.assertEqual(route.cli_default_model("codex"), "gpt-6.1-sol")
        self.assertEqual(route.cli_default_model("claude"), "sonnet")
        self.assertEqual(route.cli_default_model("agy"), "gemini-3.8-flash-medium")
        self.assertEqual(route.cli_default_model("ollama"), "",
                         "ollama resolves its pick at run time, not in the catalogue")
        self.assertEqual(route.cli_default_model("bogus"), "")

    def test_admission_binds_the_real_cli_default_model(self):
        """T-423 C-02 (the documented repro): an empty-Model devin launch resolves
        swe-2-high through the live catalogue and is refused when that model is
        flag-deactivated; flag-clean flags admit the same default unchanged."""
        route, gate = self.route, self.gate
        task_file = Path(self.tmp.name) / "T-001-probe.md"
        task_file.write_text(TASK, encoding="utf-8")
        task = {"id": "T-001", "file": str(task_file),
                "role": "developer", "tool": "devin", "model": "", "effort": None}
        rec = dict(json.loads((self.rt_dir / "T-001.route.json").read_text(encoding="utf-8"))[0],
                   requirementsHash=gate.requirements_hash(task_file.read_text(encoding="utf-8")))
        (self.rt_dir / "T-001.route.json").write_text(json.dumps([rec]), encoding="utf-8")
        st = {"platforms": {}, "providers": {},
              "models": {"devin": {"swe-2-high": {"enabled": False}}}}
        for tool in ("devin", None):
            with self.subTest(tool=tool), \
                    patch.dict(os.environ, {"AGENTFLOW_DEVIN_ARGS": ""}), \
                    patch.object(route, "project_state", return_value=st):
                problems, _ev = route.admission(task, tool, rt_dir=self.rt_dir)
            self.assertTrue(problems)
            self.assertIn("swe-2-high", problems[0])
            self.assertIn("deactivated", problems[0])
        with patch.dict(os.environ, {"AGENTFLOW_DEVIN_ARGS": ""}), \
                patch.object(route, "project_state", return_value=self.state()):
            problems, _ev = route.admission(task, "devin", rt_dir=self.rt_dir)
        self.assertEqual(problems, [])

    def test_admission_refuses_an_undeclared_cli_default(self):
        """T-423 C-03: a managed CLI whose true default the catalogue cannot
        declare never runs an unchecked identity silently - an unattended
        launch is refused, and a --manual attempt (the human's own session)
        gets a visible warning recorded with the admission."""
        route, gate = self.route, self.gate
        task_file = Path(self.tmp.name) / "T-001-probe.md"
        task_file.write_text(TASK, encoding="utf-8")
        task = {"id": "T-001", "file": str(task_file),
                "role": "developer", "tool": "devin", "model": "", "effort": None}
        rec = dict(json.loads((self.rt_dir / "T-001.route.json").read_text(encoding="utf-8"))[0],
                   requirementsHash=gate.requirements_hash(task_file.read_text(encoding="utf-8")))
        (self.rt_dir / "T-001.route.json").write_text(json.dumps([rec]), encoding="utf-8")

        def no_default(tool, model=None, opts=None):
            if model is not None:
                return None, None
            return "devin", {"tool": "devin", "tier": "high"}  # declares no model

        with patch.dict(os.environ, {"AGENTFLOW_DEVIN_ARGS": ""}), \
                patch.object(route.quota_groups, "option_for", side_effect=no_default), \
                patch.object(route, "project_state", return_value=self.state()):
            problems, ev = route.admission(task, "devin", rt_dir=self.rt_dir)
        self.assertIsNone(ev)
        self.assertTrue(problems)
        self.assertIn("no default model", problems[0])
        with patch.dict(os.environ, {"AGENTFLOW_DEVIN_ARGS": ""}), \
                patch.object(route.quota_groups, "option_for", side_effect=no_default), \
                patch.object(route, "project_state", return_value=self.state()), \
                patch("sys.stderr", new_callable=io.StringIO) as err:
            problems, ev = route.admission(task, None, rt_dir=self.rt_dir)
        self.assertEqual(problems, [], "a --manual attempt is warned, not refused")
        self.assertIn("no default model", ev["warning"])
        self.assertIn("no default model", err.getvalue())


class SharedFailoverCandidatesTests(unittest.TestCase):
    """T-354 U-01..U-03: shared_failover_candidates is the single ordered reserve source a
    failover consumer shares with routing - no second static table. The admission order and
    the configured 'recommended' list rank it; the option catalogue, local usable flags and
    the hold registry tick.py records decide who can serve."""

    CFG = {
        "prefer": ["devin"],
        "recommended": {"high": ["devin-swe-2", "codex-x"], "default": ["devin-swe-2"]},
        "options": {
            "devin-swe-2": {"tool": "devin", "quota_group": "devin",
                            "model_by_effort": {"medium": "swe-2-medium", "high": "swe-2-high"},
                            "roles": ["developer", "tester"]},
            "codex-x": {"tool": "codex", "model": "gpt-x", "quota_group": "codex",
                        "efforts": ["low", "medium", "high"]},
            "codex-y": {"tool": "codex", "model": "gpt-y",
                        "efforts": ["low", "medium", "high", "xhigh", "max", "ultra"]},
            "agy-low": {"tool": "agy", "model": "gemini-low", "quota_group": "agy-gemini",
                        "efforts": ["low"]},
            "claude-old": {"tool": "claude", "model": "sonnet", "until": "2020-01-01"},
        },
    }

    def setUp(self):
        sys.path.insert(0, str(FLOW / "tools"))
        import route  # noqa: E402
        self.route = route

    def candidates(self, cfg=None, required_effort=None, lim=None, usable=True):
        route = self.route
        lim = lim or (lambda tool, group=None: None)
        usable = usable if callable(usable) else (lambda tool, group=None: usable)
        with patch.object(route.machine_capacity, "limit_until", side_effect=lim) as limits, \
                patch.object(route, "cli_usable", side_effect=usable):
            res = route.shared_failover_candidates(cfg or self.CFG, required_effort)
        return res, limits

    def test_order_identity_and_exclusion_reasons(self):
        res, limits = self.candidates(required_effort="high")
        self.assertEqual([c["option"] for c in res["candidates"]],
                         ["devin-swe-2", "codex-x", "codex-y"],
                         "preferred CLIs first, then the configured recommended order, then name")
        first, _x, y = res["candidates"]
        self.assertEqual((first["tool"], first["model"], first["effort"], first["resolved_tier"]),
                         ("devin", "swe-2-high", None, "high"))
        self.assertIs(first["usable_locally"], True)
        self.assertEqual((first["held_state"], first["held_until"], first["state"], first["reason"]),
                         ("free", None, "unknown", ""))
        self.assertEqual((y["model"], y["effort"], y["resolved_tier"]), ("gpt-y", "high", "high"))
        self.assertEqual(res["excluded"]["claude-old"], "until 2020-01-01 has passed")
        self.assertIn("needs effort >= high", res["excluded"]["agy-low"])
        limits.assert_any_call("devin", "devin")
        limits.assert_any_call("codex", "codex")

    def test_held_and_missing_states_are_honest(self):
        end = datetime.now(timezone.utc) + timedelta(hours=1)
        stamp = end.strftime("%Y-%m-%dT%H:%M:%SZ")
        res, _ = self.candidates(required_effort="high",
                                 lim=lambda tool, group=None: end
                                 if (tool, group) == ("devin", "devin") else None,
                                 usable=lambda tool, group=None: tool != "codex")
        devin, codex, _y = res["candidates"]
        self.assertEqual((devin["held_state"], devin["held_until"], devin["state"],
                          devin["usable_locally"], devin["reason"]),
                         ("held", stamp, "held", False, f"limited until {stamp}"))
        self.assertEqual((codex["held_state"], codex["state"], codex["usable_locally"], codex["reason"]),
                         ("free", "missing", False, "no codex executable"))

    def test_without_requirement_the_option_ceiling_is_reported(self):
        res, _ = self.candidates()
        agy = next(c for c in res["candidates"] if c["option"] == "agy-low")
        self.assertEqual((agy["model"], agy["effort"], agy["resolved_tier"]),
                         ("gemini-low", "low", "low"),
                         "adequate below the default tier: the entry reports the best it can express")
        self.assertIn("claude-old", res["excluded"], "static windows still rule options out")

    def test_floor_effort_is_the_requirement_when_none_is_given(self):
        cfg = {**self.CFG, "floor": {"option": "devin-swe-2", "effort": "high"}}
        res, _ = self.candidates(cfg=cfg)
        self.assertIn("agy-low", res["excluded"],
                      "the project floor lifts an unstated requirement; it never lowers it")
        self.assertEqual(res["required"], {"effort": "high", "complexity": None})



LIVE_DEVIN_CATALOG = {
    "adaptive": {
        "adaptive": ["Adaptive", None],
    },
    "swe-2.1": {
        "swe-2-1-medium": ["SWE-2.1 Medium", "Free"],
        "swe-2-1": ["SWE-2.1", "Free"],
        "swe-2-1-low": ["SWE-2.1 Low", "Free"],
        "swe-2-1-high": ["SWE-2.1 High", "Free"],
        "swe-2-1-xhigh": ["SWE-2.1 XHigh", "Free"],
        "swe-2-1-max": ["SWE-2.1 Max", "Free"],
        "swe-2-1-low-lightning": ["SWE-2.1 Ultrafast Low", "High cost"],
        "swe-2-1-medium-lightning": ["SWE-2.1 Ultrafast Medium", "High cost"],
        "swe-2-1-lightning": ["SWE-2.1 Ultrafast", "High cost"],
        "swe-2-1-high-lightning": ["SWE-2.1 Ultrafast High", "High cost"],
        "swe-2-1-xhigh-lightning": ["SWE-2.1 Ultrafast XHigh", "High cost"],
        "swe-2-1-max-lightning": ["SWE-2.1 Ultrafast Max", "High cost"],
    },
    "swe-2": {
        "swe-2-high": ["SWE-2 High", "Free"],
        "swe-2-medium": ["SWE-2 Medium", "Free"],
        "swe-2-max": ["SWE-2 Max", "Free"],
        "swe-2-medium-lightning": ["SWE-2 Medium Ultrafast", "High cost"],
        "swe-2-high-lightning": ["SWE-2 High Ultrafast", "High cost"],
        "swe-2-max-lightning": ["SWE-2 Max Ultrafast", "High cost"],
    },
    "swe-2-flash": {
        "swe-2-flash-medium": ["SWE-2 Flash Medium", "Free"],
        "swe-2-flash-high": ["SWE-2 Flash High", "Free"],
        "swe-2-flash-max": ["SWE-2 Flash Max", "Free"],
        "swe-2-flash-medium-lightning": ["SWE-2 Flash Medium Ultrafast", "Med cost"],
        "swe-2-flash-high-lightning": ["SWE-2 Flash High Ultrafast", "Med cost"],
        "swe-2-flash-max-lightning": ["SWE-2 Flash Max Ultrafast", "Med cost"],
    },
    "claude-fable-5.2": {
        "claude-fable-5-2-medium": ["Claude Fable 5.2 Medium", "High cost"],
        "claude-fable-5-2-low": ["Claude Fable 5.2 Low", "High cost"],
        "claude-fable-5-2-high": ["Claude Fable 5.2 High", "High cost"],
        "claude-fable-5-2-xhigh": ["Claude Fable 5.2 XHigh", "High cost"],
        "claude-fable-5-2-max": ["Claude Fable 5.2 Max", "High cost"],
        "claude-fable-5-2-low-fast": ["Claude Fable 5.2 Low Fast", "High cost"],
        "claude-fable-5-2-medium-fast": ["Claude Fable 5.2 Medium Fast", "High cost"],
        "claude-fable-5-2-high-fast": ["Claude Fable 5.2 High Fast", "High cost"],
        "claude-fable-5-2-xhigh-fast": ["Claude Fable 5.2 XHigh Fast", "High cost"],
        "claude-fable-5-2-max-fast": ["Claude Fable 5.2 Max Fast", "High cost"],
    },
    "claude-opus-5.5": {
        "claude-opus-5-5-medium": ["Claude Opus 5.5 Medium", "High cost"],
        "claude-opus-5-5-low": ["Claude Opus 5.5 Low", "High cost"],
        "claude-opus-5-5-high": ["Claude Opus 5.5 High", "High cost"],
        "claude-opus-5-5-xhigh": ["Claude Opus 5.5 XHigh", "High cost"],
        "claude-opus-5-5-max": ["Claude Opus 5.5 Max", "High cost"],
        "claude-opus-5-5-low-fast": ["Claude Opus 5.5 Low Fast", "High cost"],
        "claude-opus-5-5-medium-fast": ["Claude Opus 5.5 Medium Fast", "High cost"],
        "claude-opus-5-5-high-fast": ["Claude Opus 5.5 High Fast", "High cost"],
        "claude-opus-5-5-xhigh-fast": ["Claude Opus 5.5 XHigh Fast", "High cost"],
        "claude-opus-5-5-max-fast": ["Claude Opus 5.5 Max Fast", "High cost"],
    },
    "gpt-6.2-astra": {
        "gpt-6-2-astra-medium": ["GPT-6.2 Astra Medium Thinking", "High cost"],
        "gpt-6-2-astra-low": ["GPT-6.2 Astra Low Thinking", "High cost"],
        "gpt-6-2-astra-high": ["GPT-6.2 Astra High Thinking", "High cost"],
        "gpt-6-2-astra-xhigh": ["GPT-6.2 Astra XHigh Thinking", "High cost"],
        "gpt-6-2-astra-max": ["GPT-6.2 Astra Max Thinking", "High cost"],
        "gpt-6-2-astra-low-priority": ["GPT-6.2 Astra Low Thinking Fast", "High cost"],
        "gpt-6-2-astra-medium-priority": ["GPT-6.2 Astra Medium Thinking Fast", "High cost"],
        "gpt-6-2-astra-high-priority": ["GPT-6.2 Astra High Thinking Fast", "High cost"],
        "gpt-6-2-astra-xhigh-priority": ["GPT-6.2 Astra XHigh Thinking Fast", "High cost"],
        "gpt-6-2-astra-max-priority": ["GPT-6.2 Astra Max Thinking Fast", "High cost"],
    },
    "gpt-6-astra": {
        "gpt-6-astra-medium": ["GPT-6 Astra Medium Thinking", "High cost"],
        "gpt-6-astra-low": ["GPT-6 Astra Low Thinking", "High cost"],
        "gpt-6-astra-high": ["GPT-6 Astra High Thinking", "High cost"],
        "gpt-6-astra-xhigh": ["GPT-6 Astra XHigh Thinking", "High cost"],
        "gpt-6-astra-max": ["GPT-6 Astra Max Thinking", "High cost"],
        "gpt-6-astra-low-priority": ["GPT-6 Astra Low Thinking Fast", "High cost"],
        "gpt-6-astra-medium-priority": ["GPT-6 Astra Medium Thinking Fast", "High cost"],
        "gpt-6-astra-high-priority": ["GPT-6 Astra High Thinking Fast", "High cost"],
        "gpt-6-astra-xhigh-priority": ["GPT-6 Astra XHigh Thinking Fast", "High cost"],
        "gpt-6-astra-max-priority": ["GPT-6 Astra Max Thinking Fast", "High cost"],
    },
    "gpt-6-sol": {
        "gpt-6-sol-medium": ["GPT-6 Sol Medium Thinking", "Med cost"],
        "gpt-6-sol-none": ["GPT-6 Sol No Thinking", "Med cost"],
        "gpt-6-sol-low": ["GPT-6 Sol Low Thinking", "Med cost"],
        "gpt-6-sol-high": ["GPT-6 Sol High Thinking", "Med cost"],
        "gpt-6-sol-xhigh": ["GPT-6 Sol XHigh Thinking", "Med cost"],
        "gpt-6-sol-max": ["GPT-6 Sol Max Thinking", "Med cost"],
        "gpt-6-sol-none-priority": ["GPT-6 Sol No Thinking Fast", "High cost"],
        "gpt-6-sol-low-priority": ["GPT-6 Sol Low Thinking Fast", "High cost"],
        "gpt-6-sol-medium-priority": ["GPT-6 Sol Medium Thinking Fast", "High cost"],
        "gpt-6-sol-high-priority": ["GPT-6 Sol High Thinking Fast", "High cost"],
        "gpt-6-sol-xhigh-priority": ["GPT-6 Sol XHigh Thinking Fast", "High cost"],
        "gpt-6-sol-max-priority": ["GPT-6 Sol Max Thinking Fast", "High cost"],
    },
    "gpt-6-luna": {
        "gpt-6-luna-medium": ["GPT-6 Luna Medium Thinking", "Low cost"],
        "gpt-6-luna-none": ["GPT-6 Luna No Thinking", "Low cost"],
        "gpt-6-luna-low": ["GPT-6 Luna Low Thinking", "Low cost"],
        "gpt-6-luna-high": ["GPT-6 Luna High Thinking", "Low cost"],
        "gpt-6-luna-xhigh": ["GPT-6 Luna XHigh Thinking", "Low cost"],
        "gpt-6-luna-max": ["GPT-6 Luna Max Thinking", "Low cost"],
        "gpt-6-luna-none-priority": ["GPT-6 Luna No Thinking Fast", "Low cost"],
        "gpt-6-luna-low-priority": ["GPT-6 Luna Low Thinking Fast", "Low cost"],
        "gpt-6-luna-medium-priority": ["GPT-6 Luna Medium Thinking Fast", "Low cost"],
        "gpt-6-luna-high-priority": ["GPT-6 Luna High Thinking Fast", "Low cost"],
        "gpt-6-luna-xhigh-priority": ["GPT-6 Luna XHigh Thinking Fast", "Low cost"],
        "gpt-6-luna-max-priority": ["GPT-6 Luna Max Thinking Fast", "Low cost"],
    },
    "gemini-4-carbon": {
        "gemini-4-carbon-medium": ["Gemini 4 Carbon Medium", "High cost"],
        "gemini-4-carbon-low": ["Gemini 4 Carbon Low", "High cost"],
        "gemini-4-carbon-high": ["Gemini 4 Carbon High", "High cost"],
    },
    "kimi-k3.1-pro": {
        "kimi-k3-1-pro-max": ["Kimi K3.1 Pro Max", "Med cost"],
        "kimi-k3-1-pro-low": ["Kimi K3.1 Pro Low", "Med cost"],
        "kimi-k3-1-pro-medium": ["Kimi K3.1 Pro Medium", "Med cost"],
        "kimi-k3-1-pro-high": ["Kimi K3.1 Pro High", "Med cost"],
    },
    "glm-5.3": {
        "glm-5-3-low": ["GLM-5.3 Low", "Low cost"],
        "glm-5-3-high": ["GLM-5.3 High", "Low cost"],
        "glm-5-3-max": ["GLM-5.3 Max", "Low cost"],
    },
    "claude-sonnet-5.5": {
        "claude-sonnet-5-5-medium": ["Claude Sonnet 5.5 Medium", "Med cost"],
        "claude-sonnet-5-5-low": ["Claude Sonnet 5.5 Low", "Med cost"],
        "claude-sonnet-5-5-high": ["Claude Sonnet 5.5 High", "Med cost"],
        "claude-sonnet-5-5-xhigh": ["Claude Sonnet 5.5 XHigh", "Med cost"],
        "claude-sonnet-5-5-max": ["Claude Sonnet 5.5 Max", "Med cost"],
    },
    "gemini-3.8-flash": {
        "gemini-3-8-flash-medium": ["Gemini 3.8 Flash Medium", "Med cost"],
        "gemini-3-8-flash-low": ["Gemini 3.8 Flash Low", "Med cost"],
        "gemini-3-8-flash-high": ["Gemini 3.8 Flash High", "Med cost"],
    },
    "claude-opus-4.7": {
        "claude-opus-4-7-medium": ["Claude Opus 4.7 Medium", "High cost"],
        "claude-opus-4-7-low": ["Claude Opus 4.7 Low", "High cost"],
        "claude-opus-4-7-high": ["Claude Opus 4.7 High", "High cost"],
        "claude-opus-4-7-xhigh": ["Claude Opus 4.7 XHigh", "High cost"],
        "claude-opus-4-7-max": ["Claude Opus 4.7 Max", "High cost"],
    },
    "claude-opus-4.8": {
        "claude-opus-4-8-medium": ["Claude Opus 4.8 Medium", "High cost"],
        "claude-opus-4-8-low": ["Claude Opus 4.8 Low", "High cost"],
        "claude-opus-4-8-high": ["Claude Opus 4.8 High", "High cost"],
        "claude-opus-4-8-xhigh": ["Claude Opus 4.8 XHigh", "High cost"],
        "claude-opus-4-8-max": ["Claude Opus 4.8 Max", "High cost"],
    },
    "claude-opus-5": {
        "claude-opus-5-medium": ["Claude Opus 5 Medium", "High cost"],
        "claude-opus-5-low": ["Claude Opus 5 Low", "High cost"],
        "claude-opus-5-high": ["Claude Opus 5 High", "High cost"],
        "claude-opus-5-xhigh": ["Claude Opus 5 XHigh", "High cost"],
        "claude-opus-5-max": ["Claude Opus 5 Max", "High cost"],
        "claude-opus-5-low-fast": ["Claude Opus 5 Low Fast", "High cost"],
        "claude-opus-5-medium-fast": ["Claude Opus 5 Medium Fast", "High cost"],
        "claude-opus-5-high-fast": ["Claude Opus 5 High Fast", "High cost"],
        "claude-opus-5-xhigh-fast": ["Claude Opus 5 XHigh Fast", "High cost"],
        "claude-opus-5-max-fast": ["Claude Opus 5 Max Fast", "High cost"],
    },
    "claude-fable-5": {
        "claude-5-fable-low": ["Claude Fable 5 Low", "High cost"],
        "claude-5-fable-medium": ["Claude Fable 5 Medium", "High cost"],
        "claude-5-fable-high": ["Claude Fable 5 High", "High cost"],
        "claude-5-fable-xhigh": ["Claude Fable 5 XHigh", "High cost"],
        "claude-5-fable-max": ["Claude Fable 5 Max", "High cost"],
    },
    "claude-fable-5.1": {
        "claude-fable-5-1-low": ["Claude Fable 5.1 Low", "High cost"],
        "claude-fable-5-1-medium": ["Claude Fable 5.1 Medium", "High cost"],
        "claude-fable-5-1-high": ["Claude Fable 5.1 High", "High cost"],
        "claude-fable-5-1-xhigh": ["Claude Fable 5.1 XHigh", "High cost"],
        "claude-fable-5-1-max": ["Claude Fable 5.1 Max", "High cost"],
    },
    "claude-sonnet-5": {
        "claude-sonnet-5-low": ["Claude Sonnet 5 Low", "Med cost"],
        "claude-sonnet-5-medium": ["Claude Sonnet 5 Medium", "Med cost"],
        "claude-sonnet-5-high": ["Claude Sonnet 5 High", "Med cost"],
        "claude-sonnet-5-xhigh": ["Claude Sonnet 5 XHigh", "Med cost"],
        "claude-sonnet-5-max": ["Claude Sonnet 5 Max", "Med cost"],
    },
    "claude-haiku-5.5": {
        "claude-haiku-5-5-low": ["Claude Haiku 5.5 Low", "Low cost"],
        "claude-haiku-5-5-medium": ["Claude Haiku 5.5 Medium", "Low cost"],
        "claude-haiku-5-5-high": ["Claude Haiku 5.5 High", "Low cost"],
        "claude-haiku-5-5-xhigh": ["Claude Haiku 5.5 XHigh", "Low cost"],
        "claude-haiku-5-5-max": ["Claude Haiku 5.5 Max", "Low cost"],
    },
    "gemini-3.5-flash": {
        "gemini-3-5-flash-minimal": ["Gemini 3.5 Flash Minimal", "Med cost"],
        "gemini-3-5-flash-low": ["Gemini 3.5 Flash Low", "Med cost"],
        "gemini-3-5-flash-medium": ["Gemini 3.5 Flash Medium", "Med cost"],
        "gemini-3-5-flash-high": ["Gemini 3.5 Flash High", "Med cost"],
    },
    "gemini-3.6-flash": {
        "gemini-3-6-flash-minimal": ["Gemini 3.6 Flash Minimal", "Med cost"],
        "gemini-3-6-flash-low": ["Gemini 3.6 Flash Low", "Med cost"],
        "gemini-3-6-flash-medium": ["Gemini 3.6 Flash Medium", "Med cost"],
        "gemini-3-6-flash-high": ["Gemini 3.6 Flash High", "Med cost"],
    },
    "gemini-3.7-flash": {
        "gemini-3-7-flash-low": ["Gemini 3.7 Flash Low", "Med cost"],
        "gemini-3-7-flash-medium": ["Gemini 3.7 Flash Medium", "Med cost"],
        "gemini-3-7-flash-high": ["Gemini 3.7 Flash High", "Med cost"],
    },
    "gemini-4-argon": {
        "gemini-4-argon-low": ["Gemini 4 Argon Low", "High cost"],
        "gemini-4-argon-medium": ["Gemini 4 Argon Medium", "High cost"],
        "gemini-4-argon-high": ["Gemini 4 Argon High", "High cost"],
    },
    "gemini-4-hydrogen": {
        "gemini-4-hydrogen-low": ["Gemini 4 Hydrogen Low", "Med cost"],
        "gemini-4-hydrogen-medium": ["Gemini 4 Hydrogen Medium", "Med cost"],
        "gemini-4-hydrogen-high": ["Gemini 4 Hydrogen High", "Med cost"],
        "gemini-4-hydrogen-xhigh": ["Gemini 4 Hydrogen XHigh", "Med cost"],
    },
    "gemini-4-neon": {
        "gemini-4-neon-low": ["Gemini 4 Neon Low", "High cost"],
        "gemini-4-neon-medium": ["Gemini 4 Neon Medium", "High cost"],
        "gemini-4-neon-high": ["Gemini 4 Neon High", "High cost"],
        "gemini-4-neon-xhigh": ["Gemini 4 Neon XHigh", "High cost"],
    },
    "gpt-5.6-sol": {
        "gpt-5-6-sol-none": ["GPT-5.6 Sol No Thinking", "High cost"],
        "gpt-5-6-sol-low": ["GPT-5.6 Sol Low Thinking", "High cost"],
        "gpt-5-6-sol-medium": ["GPT-5.6 Sol Medium Thinking", "High cost"],
        "gpt-5-6-sol-high": ["GPT-5.6 Sol High Thinking", "High cost"],
        "gpt-5-6-sol-xhigh": ["GPT-5.6 Sol XHigh Thinking", "High cost"],
        "gpt-5-6-sol-max": ["GPT-5.6 Sol Max Thinking", "High cost"],
        "gpt-5-6-sol-none-priority": ["GPT-5.6 Sol No Thinking Fast", "High cost"],
        "gpt-5-6-sol-low-priority": ["GPT-5.6 Sol Low Thinking Fast", "High cost"],
        "gpt-5-6-sol-medium-priority": ["GPT-5.6 Sol Medium Thinking Fast", "High cost"],
        "gpt-5-6-sol-high-priority": ["GPT-5.6 Sol High Thinking Fast", "High cost"],
        "gpt-5-6-sol-xhigh-priority": ["GPT-5.6 Sol XHigh Thinking Fast", "High cost"],
        "gpt-5-6-sol-max-priority": ["GPT-5.6 Sol Max Thinking Fast", "High cost"],
    },
    "gpt-5.6-terra": {
        "gpt-5-6-terra-none": ["GPT-5.6 Terra No Thinking", "Med cost"],
        "gpt-5-6-terra-low": ["GPT-5.6 Terra Low Thinking", "Med cost"],
        "gpt-5-6-terra-medium": ["GPT-5.6 Terra Medium Thinking", "Med cost"],
        "gpt-5-6-terra-high": ["GPT-5.6 Terra High Thinking", "Med cost"],
        "gpt-5-6-terra-xhigh": ["GPT-5.6 Terra XHigh Thinking", "Med cost"],
        "gpt-5-6-terra-max": ["GPT-5.6 Terra Max Thinking", "Med cost"],
        "gpt-5-6-terra-none-priority": ["GPT-5.6 Terra No Thinking Fast", "High cost"],
        "gpt-5-6-terra-low-priority": ["GPT-5.6 Terra Low Thinking Fast", "High cost"],
        "gpt-5-6-terra-medium-priority": ["GPT-5.6 Terra Medium Thinking Fast", "High cost"],
        "gpt-5-6-terra-high-priority": ["GPT-5.6 Terra High Thinking Fast", "High cost"],
        "gpt-5-6-terra-xhigh-priority": ["GPT-5.6 Terra XHigh Thinking Fast", "High cost"],
        "gpt-5-6-terra-max-priority": ["GPT-5.6 Terra Max Thinking Fast", "High cost"],
    },
    "gpt-5.6-luna": {
        "gpt-5-6-luna-none": ["GPT-5.6 Luna No Thinking", "Low cost"],
        "gpt-5-6-luna-low": ["GPT-5.6 Luna Low Thinking", "Low cost"],
        "gpt-5-6-luna-medium": ["GPT-5.6 Luna Medium Thinking", "Low cost"],
        "gpt-5-6-luna-high": ["GPT-5.6 Luna High Thinking", "Low cost"],
        "gpt-5-6-luna-xhigh": ["GPT-5.6 Luna XHigh Thinking", "Low cost"],
        "gpt-5-6-luna-max": ["GPT-5.6 Luna Max Thinking", "Low cost"],
        "gpt-5-6-luna-none-priority": ["GPT-5.6 Luna No Thinking Fast", "Low cost"],
        "gpt-5-6-luna-low-priority": ["GPT-5.6 Luna Low Thinking Fast", "Low cost"],
        "gpt-5-6-luna-medium-priority": ["GPT-5.6 Luna Medium Thinking Fast", "Low cost"],
        "gpt-5-6-luna-high-priority": ["GPT-5.6 Luna High Thinking Fast", "Low cost"],
        "gpt-5-6-luna-xhigh-priority": ["GPT-5.6 Luna XHigh Thinking Fast", "Low cost"],
        "gpt-5-6-luna-max-priority": ["GPT-5.6 Luna Max Thinking Fast", "Low cost"],
    },
    "gpt-6.2-sol": {
        "gpt-6-2-sol-low": ["GPT-6.2 Sol Low Thinking", "Med cost"],
        "gpt-6-2-sol-medium": ["GPT-6.2 Sol Medium Thinking", "Med cost"],
        "gpt-6-2-sol-high": ["GPT-6.2 Sol High Thinking", "Med cost"],
        "gpt-6-2-sol-xhigh": ["GPT-6.2 Sol XHigh Thinking", "Med cost"],
        "gpt-6-2-sol-max": ["GPT-6.2 Sol Max Thinking", "Med cost"],
        "gpt-6-2-sol-low-priority": ["GPT-6.2 Sol Low Thinking Fast", "High cost"],
        "gpt-6-2-sol-medium-priority": ["GPT-6.2 Sol Medium Thinking Fast", "High cost"],
        "gpt-6-2-sol-high-priority": ["GPT-6.2 Sol High Thinking Fast", "High cost"],
        "gpt-6-2-sol-xhigh-priority": ["GPT-6.2 Sol XHigh Thinking Fast", "High cost"],
        "gpt-6-2-sol-max-priority": ["GPT-6.2 Sol Max Thinking Fast", "High cost"],
    },
    "gpt-6.1-sol": {
        "gpt-6-1-sol-low": ["GPT-6.1 Sol Low Thinking", "Med cost"],
        "gpt-6-1-sol-medium": ["GPT-6.1 Sol Medium Thinking", "Med cost"],
        "gpt-6-1-sol-high": ["GPT-6.1 Sol High Thinking", "Med cost"],
        "gpt-6-1-sol-xhigh": ["GPT-6.1 Sol XHigh Thinking", "Med cost"],
        "gpt-6-1-sol-max": ["GPT-6.1 Sol Max Thinking", "Med cost"],
        "gpt-6-1-sol-low-priority": ["GPT-6.1 Sol Low Thinking Fast", "High cost"],
        "gpt-6-1-sol-medium-priority": ["GPT-6.1 Sol Medium Thinking Fast", "High cost"],
        "gpt-6-1-sol-high-priority": ["GPT-6.1 Sol High Thinking Fast", "High cost"],
        "gpt-6-1-sol-xhigh-priority": ["GPT-6.1 Sol XHigh Thinking Fast", "High cost"],
        "gpt-6-1-sol-max-priority": ["GPT-6.1 Sol Max Thinking Fast", "High cost"],
    },
    "gpt-6.1-terra": {
        "gpt-6-1-terra-low": ["GPT-6.1 Terra Low Thinking", "Med cost"],
        "gpt-6-1-terra-medium": ["GPT-6.1 Terra Medium Thinking", "Med cost"],
        "gpt-6-1-terra-high": ["GPT-6.1 Terra High Thinking", "Med cost"],
        "gpt-6-1-terra-xhigh": ["GPT-6.1 Terra XHigh Thinking", "Med cost"],
        "gpt-6-1-terra-max": ["GPT-6.1 Terra Max Thinking", "Med cost"],
        "gpt-6-1-terra-low-priority": ["GPT-6.1 Terra Low Thinking Fast", "Med cost"],
        "gpt-6-1-terra-medium-priority": ["GPT-6.1 Terra Medium Thinking Fast", "Med cost"],
        "gpt-6-1-terra-high-priority": ["GPT-6.1 Terra High Thinking Fast", "Med cost"],
        "gpt-6-1-terra-xhigh-priority": ["GPT-6.1 Terra XHigh Thinking Fast", "Med cost"],
        "gpt-6-1-terra-max-priority": ["GPT-6.1 Terra Max Thinking Fast", "Med cost"],
    },
    "glm-5.2": {
        "glm-5-2": ["GLM-5.2 High", "Low cost"],
        "glm-5-2-max": ["GLM-5.2 Max", "Low cost"],
        "glm-5-2-1m": ["GLM-5.2 High 1M", "Low cost"],
        "glm-5-2-max-1m": ["GLM-5.2 Max 1M", "Low cost"],
        "glm-5-2-none": ["GLM-5.2 No Thinking", "Low cost"],
        "glm-5-2-none-1m": ["GLM-5.2 No Thinking 1M", "Low cost"],
    },
    "grok-4.6": {
        "grok-4-6-low": ["Grok 4.6 Low", "Med cost"],
        "grok-4-6-medium": ["Grok 4.6 Medium", "Med cost"],
        "grok-4-6-high": ["Grok 4.6 High", "Med cost"],
        "grok-4-6-xhigh": ["Grok 4.6 XHigh", "Med cost"],
    },
    "grok-4.7": {
        "grok-4-7-low": ["Grok 4.7 Low", "Med cost"],
        "grok-4-7-medium": ["Grok 4.7 Medium", "Med cost"],
        "grok-4-7-high": ["Grok 4.7 High", "Med cost"],
        "grok-4-7-xhigh": ["Grok 4.7 XHigh", "Med cost"],
    },
    "muse-wonder": {
        "muse-wonder-1-0-minimal": ["Muse Wonder Minimal", "High cost"],
        "muse-wonder-1-0-low": ["Muse Wonder Low", "High cost"],
        "muse-wonder-1-0-medium": ["Muse Wonder Medium", "High cost"],
        "muse-wonder-1-0-high": ["Muse Wonder High", "High cost"],
        "muse-wonder-1-0-xhigh": ["Muse Wonder XHigh", "High cost"],
        "muse-wonder-1-0-max": ["Muse Wonder Max", "High cost"],
    },
    "ergo-1.0": {
        "ergo-1-0-low": ["Ergo 1.0 Low", "Low cost"],
        "ergo-1-0-medium": ["Ergo 1.0 Medium", "Low cost"],
        "ergo-1-0-high": ["Ergo 1.0 High", "Low cost"],
        "ergo-1-0-xhigh": ["Ergo 1.0 XHigh", "Low cost"],
        "ergo-1-0-max": ["Ergo 1.0 Max", "Low cost"],
    },
    "nemotron-3.5-super": {
        "nemotron-3-5-super-none": ["Nemotron 3.5 Super None", "Low cost"],
        "nemotron-3-5-super-medium": ["Nemotron 3.5 Super Medium", "Low cost"],
        "nemotron-3-5-super-high": ["Nemotron 3.5 Super High", "Low cost"],
    },
    "nemotron-3.5-lightning": {
        "nemotron-3-5-lightning-none": ["Nemotron 3.5 Lightning None", "Low cost"],
        "nemotron-3-5-lightning-high": ["Nemotron 3.5 Lightning High", "Low cost"],
    },
    "kimi-k3": {
        "kimi-k3-low": ["Kimi K3 Low", "High cost"],
        "kimi-k3-high": ["Kimi K3 High", "High cost"],
        "kimi-k3-max": ["Kimi K3 Max", "High cost"],
    },
    "glm-5.3-flash": {
        "glm-5-3-flash-low": ["GLM-5.3 Flash Low", "Low cost"],
        "glm-5-3-flash-high": ["GLM-5.3 Flash High", "Low cost"],
        "glm-5-3-flash-max": ["GLM-5.3 Flash Max", "Low cost"],
    },
    "deepseek-v4-flash": {
        "deepseek-v4-flash-high": ["DeepSeek V4 Flash High", "Low cost"],
        "deepseek-v4-flash-max": ["DeepSeek V4 Flash Max", "Low cost"],
    },
    "deepseek-v4.1-flash": {
        "deepseek-v4-1-flash-1017-none": ["DeepSeek V4.1 Flash None", "Low cost"],
        "deepseek-v4-1-flash-1017-low": ["DeepSeek V4.1 Flash Low", "Low cost"],
        "deepseek-v4-1-flash-1017-high": ["DeepSeek V4.1 Flash High", "Low cost"],
        "deepseek-v4-1-flash-1017-max": ["DeepSeek V4.1 Flash Max", "Low cost"],
    },
    "swe-1.7": {
        "swe-1-7": ["SWE-1.7 Max", "Low cost"],
        "swe-1-7-medium": ["SWE-1.7 Medium", "Low cost"],
    },
    "claude-opus-4.6": {
        "claude-opus-4-6": ["Claude Opus 4.6", "High cost"],
        "claude-opus-4-6-thinking": ["Claude Opus 4.6 Thinking", "High cost"],
        "claude-opus-4-6-1m": ["Claude Opus 4.6 1M", "High cost"],
        "claude-opus-4-6-thinking-1m": ["Claude Opus 4.6 Thinking 1M", "High cost"],
    },
    "gpt-5.4": {
        "gpt-5-4-none": ["GPT-5.4 No Thinking", "High cost"],
        "gpt-5-4-low": ["GPT-5.4 Low Thinking", "High cost"],
        "gpt-5-4-medium": ["GPT-5.4 Medium Thinking", "High cost"],
        "gpt-5-4-high": ["GPT-5.4 High Thinking", "High cost"],
        "gpt-5-4-xhigh": ["GPT-5.4 XHigh Thinking", "High cost"],
        "gpt-5-4-none-priority": ["GPT-5.4 No Thinking Fast", "High cost"],
        "gpt-5-4-low-priority": ["GPT-5.4 Low Thinking Fast", "High cost"],
        "gpt-5-4-medium-priority": ["GPT-5.4 Medium Thinking Fast", "High cost"],
        "gpt-5-4-high-priority": ["GPT-5.4 High Thinking Fast", "High cost"],
        "gpt-5-4-xhigh-priority": ["GPT-5.4 XHigh Thinking Fast", "High cost"],
    },
    "gpt-5.5": {
        "gpt-5-5-none": ["GPT-5.5 No Thinking", "High cost"],
        "gpt-5-5-low": ["GPT-5.5 Low Thinking", "High cost"],
        "gpt-5-5-medium": ["GPT-5.5 Medium Thinking", "High cost"],
        "gpt-5-5-high": ["GPT-5.5 High Thinking", "High cost"],
        "gpt-5-5-xhigh": ["GPT-5.5 XHigh Thinking", "High cost"],
        "gpt-5-5-none-priority": ["GPT-5.5 No Thinking Fast", "High cost"],
        "gpt-5-5-low-priority": ["GPT-5.5 Low Thinking Fast", "High cost"],
        "gpt-5-5-medium-priority": ["GPT-5.5 Medium Thinking Fast", "High cost"],
        "gpt-5-5-high-priority": ["GPT-5.5 High Thinking Fast", "High cost"],
        "gpt-5-5-xhigh-priority": ["GPT-5.5 XHigh Thinking Fast", "High cost"],
    },
    "gpt-5.4-mini": {
        "gpt-5-4-mini-low": ["GPT-5.4 Mini Low Thinking", "Low cost"],
        "gpt-5-4-mini-medium": ["GPT-5.4 Mini Medium Thinking", "Low cost"],
        "gpt-5-4-mini-high": ["GPT-5.4 Mini High Thinking", "Low cost"],
        "gpt-5-4-mini-xhigh": ["GPT-5.4 Mini XHigh Thinking", "Low cost"],
    },
    "claude-sonnet-4.6": {
        "claude-sonnet-4-6": ["Claude Sonnet 4.6", "High cost"],
        "claude-sonnet-4-6-thinking": ["Claude Sonnet 4.6 Thinking", "High cost"],
        "claude-sonnet-4-6-1m": ["Claude Sonnet 4.6 1M", "High cost"],
        "claude-sonnet-4-6-thinking-1m": ["Claude Sonnet 4.6 Thinking 1M", "High cost"],
    },
    "kimi-k2.6": {
        "kimi-k2-6": ["Kimi K2.6", "Low cost"],
    },
    "kimi-k2.7": {
        "kimi-k2-7": ["Kimi K2.7", "Low cost"],
    },
    "nemotron-3-ultra": {
        "nemotron-3-ultra-none": ["Nemotron 3 Ultra None", "Low cost"],
        "nemotron-3-ultra-medium": ["Nemotron 3 Ultra Medium", "Low cost"],
        "nemotron-3-ultra-high": ["Nemotron 3 Ultra High", "Low cost"],
    },
    "swe-1.6": {
        "swe-1-6": ["SWE-1.6", "Low cost"],
    },
    "deepseek-v4-pro": {
        "deepseek-v4-pro-high": ["DeepSeek V4 Pro High", "Low cost"],
        "deepseek-v4-pro-max": ["DeepSeek V4 Pro Max", "Low cost"],
    },
}

# Real captured ids proving the fusion naming grammar, 'fusion-<primary uid>-sidekick-<sidekick uid>'
# (the family lists ~830 generated pairings; the fixture validates the grammar instead of enumerating).
LIVE_FUSION_SAMPLE = [
    "fusion-claude-opus-5-5-medium-sidekick-swe-2-medium",
    "fusion-claude-opus-5-5-medium-sidekick-swe-2-1-medium",
    "fusion-claude-sonnet-5-5-low-sidekick-swe-2-medium",
    "fusion-gpt-6-2-astra-max-fast-sidekick-swe-2-medium",
]


def live_label_tier(label):
    """The effort tier a live variant's label declares: 'SWE-2.1 Ultrafast High' -> 'high',
    'GPT-6 Sol No Thinking' -> 'none', 'Claude Opus 4.6' -> None (a bare family default)."""
    if "No Thinking" in label or label.endswith(" None"):
        return "none"
    words = label.split()
    for w in ("Minimal", "XHigh", "Max", "High", "Medium", "Low"):
        if w in words:
            return w.lower()
    return None


def fusion_decompose(uid):
    m = re.match(r"^fusion-(.+)-sidekick-(.+)$", uid)
    return m.groups() if m else None


class LiveCatalogConsistencyTests(unittest.TestCase):
    """T-460: model-options.json against the captured live `devin models list` fixture
    (57 families, captured 2026-12-09 via --format json) and the human's 2026-12-08 strict
    Devin-only rule. The fixture pins live reality so the suite stays offline - tests must
    never re-query the CLI."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(FLOW / "tools"))
        import route
        cls.route = route
        cls.cfg = json.loads((FLOW / "docs" / "model-options.json").read_text(encoding="utf-8"))
        cls.devin = {n: o for n, o in cls.cfg["options"].items() if o.get("tool") == "devin"}
        cls.live_ids = {u for fam in LIVE_DEVIN_CATALOG.values() for u in fam}
        cls.labels = {u: v[0] for fam in LIVE_DEVIN_CATALOG.values() for u, v in fam.items()}
        cls.live_cost = {u: v[1] for fam in LIVE_DEVIN_CATALOG.values() for u, v in fam.items()}

    @staticmethod
    def option_ids(o):
        return ([o["model"]] if o.get("model") else []) + list((o.get("model_by_effort") or {}).values())

    def fusion_ok(self, uid):
        parts = fusion_decompose(uid)
        return bool(parts) and parts[0] in self.live_ids and parts[1] in self.live_ids

    def test_no_devin_option_names_a_model_absent_from_the_live_list(self):
        for name, o in self.devin.items():
            for uid in self.option_ids(o):
                self.assertTrue(uid in self.live_ids or self.fusion_ok(uid),
                                f"{name}: '{uid}' is not a live devin model id")

    def test_every_live_family_is_represented(self):
        covered = set()
        for o in self.devin.values():
            for uid in self.option_ids(o):
                if fusion_decompose(uid):
                    covered.add("fusion")
                else:
                    covered.add(next((s for s, fam in LIVE_DEVIN_CATALOG.items() if uid in fam), None))
        missing = set(LIVE_DEVIN_CATALOG) - covered
        self.assertFalse(missing, f"live families without a devin option: {sorted(missing)}")

    def test_model_by_effort_ids_are_the_live_variants_for_that_tier(self):
        for name, o in self.devin.items():
            for tier, uid in (o.get("model_by_effort") or {}).items():
                parts = fusion_decompose(uid)
                uid = parts[0] if parts else uid  # a fusion id's tier is its primary's label tier
                self.assertEqual(live_label_tier(self.labels[uid]), tier,
                                 f"{name}: '{uid}' is not the live '{tier}' variant")

    def test_cost_is_encoded_per_option_and_matches_the_live_pricing(self):
        for name, o in self.devin.items():
            cost = o.get("cost")
            self.assertIsInstance(cost, str, f"{name}: the free/paid distinction is not encoded")
            uids = [u for u in self.option_ids(o) if not fusion_decompose(u)]
            tiers = {self.live_cost[u] for u in uids}
            expected = "free" if tiers == {"Free"} else "paid"
            self.assertTrue(cost.startswith(expected),
                            f"{name}: cost '{cost}' but the live list marks {sorted(tiers)}")

    def test_the_free_options_are_exactly_the_live_free_tier(self):
        free = sorted(n for n, o in self.devin.items() if str(o.get("cost")).startswith("free"))
        self.assertEqual(free, ["devin", "devin-swe-2", "devin-swe-2-flash", "devin-swe-2.1"],
                         "the human's 2026-12-08 free tier: swe-2.1 (all standard tiers), "
                         "swe-2 medium/high/max, swe-2-flash medium/high/max")

    def test_every_non_devin_option_is_statically_excluded(self):
        route = self.route
        for name, o in self.cfg["options"].items():
            if o.get("tool") == "devin":
                continue
            self.assertIsNotNone(route.static_reason(o, "developer", None, TODAY.isoformat()),
                                 f"{name} ({o.get('tool')}): still routing-eligible today")
            if o.get("tool") == "agy":
                self.assertIn("2026-12-08", json.dumps(o),
                              f"{name}: no reference to the human's 2026-12-08 exclusion rule")
        with patch.object(route.machine_capacity, "limit_until", return_value=None), \
                patch.object(route, "cli_usable", return_value=True):
            for role in ("developer", "tester", "orchestrator"):
                for tier in ("low", "medium", "high", "xhigh", "max"):
                    res = route.shared_failover_candidates(self.cfg, tier, role=role,
                                                           today=TODAY.isoformat())
                    tools = {c["tool"] for c in res["candidates"]}
                    self.assertEqual(tools, {"devin"},
                                     f"{role}/{tier}: a non-devin CLI is still a failover candidate")
                    for name, o in self.cfg["options"].items():
                        if o.get("tool") != "devin":
                            self.assertIn(name, res["excluded"],
                                          f"{name} not excluded at {role}/{tier}")

    def test_jev_criteria_carry_the_cost_signal(self):
        self.assertEqual(self.route.criterion(self.devin["devin-swe-2.1"]).get("cost"), "free")
        self.assertTrue(str(self.route.criterion(self.devin["devin-gpt-6.2-astra"]).get("cost"))
                        .startswith("paid"))

    def test_floor_prefer_and_recommended_are_consistent(self):
        route, cfg = self.route, self.cfg
        self.assertEqual(cfg["floor"], {"option": "devin-swe-2.1", "effort": "high"})
        model, _effort, tier = route.resolve_requirement(cfg["options"]["devin-swe-2.1"], "high")
        self.assertEqual((model, tier), ("swe-2-1-high", "high"))
        self.assertEqual(cfg.get("prefer"), ["devin"])
        for tier_name, names in (cfg.get("recommended") or {}).items():
            for n in names:
                o = cfg["options"].get(n)
                self.assertIsNotNone(o, f"recommended[{tier_name}] names unknown option '{n}'")
                self.assertEqual(o.get("tool"), "devin",
                                 f"recommended[{tier_name}] names a non-devin option")
                self.assertIsNone(route.static_reason(o, "developer", None, TODAY.isoformat()),
                                  f"recommended[{tier_name}] names the excluded option '{n}'")
        self.assertIn("2026-12-08", cfg.get("policy", ""))
        self.assertIn("free", cfg.get("policy", ""))


if __name__ == "__main__":
    unittest.main()
