"""route.py against a local stand-in for the TypeSafe API: the real HTTP path, no network, no real key.
Request and answer shapes follow https://docs.typesafe.ai (api, choice, score, confidence)."""
import io
import json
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
        Devin for development, fresh independent testing and orchestration - without lowering adequacy."""
        sys.path.insert(0, str(FLOW / "tools"))
        import route  # noqa: E402
        cfg = json.loads((FLOW / "docs" / "model-options.json").read_text(encoding="utf-8"))
        policy = cfg.get("policy") or ""
        floor = cfg.get("floor") or {}
        self.assertEqual(floor.get("option"), "devin-swe-2")
        self.assertEqual(cfg["options"][floor["option"]]["tool"], "devin")
        self.assertEqual(cfg.get("prefer"), ["devin"])
        self.assertIn("fresh independent testing", policy)
        self.assertIn("orchestration", policy)
        self.assertIn("2026-11-01", policy, "the reported availability window is documented")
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
                self.assertIn("devin-swe-2", cands, f"{role}: the Devin floor option is adequate")
                order = route.admission_order(cands, cfg, {"codex-gpt-6-astra": 0.99})
                self.assertEqual(order[0], "devin-swe-2",
                                 f"{role}: an adequate Devin option leads even over a higher Jev rank")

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


if __name__ == "__main__":
    unittest.main()
