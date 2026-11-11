"""Routing core (T-074): the persisted assessment schema and the admission APIs run_task.py/tick.py
will call (launch wiring is T-076). In-process tests pin FLOW_ROOT, the options file and the
environment; the end-to-end tests run route.py in a disposable project against the local TypeSafe
stand-in - no network, no real key, no real machine registry."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest.mock import patch

FLOW = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(FLOW / "tools"))
import gate  # noqa: E402
import quota_groups  # noqa: E402
import route  # noqa: E402

TASK = """# T-099: Probe

Role: developer
Tool: devin
Model: swe-2-high
Stage: 1
Depends on: none
Branch: t-099-probe
Worktree: W:/nowhere/t-099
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

OPTS = {"options": {
    "devin-swe-2": {"tool": "devin",
                    "model_by_effort": {"medium": "swe-2-medium", "high": "swe-2-high",
                                        "max": "swe-2-max"},
                    "default_effort": "high", "quota_group": "devin"},
    "codex-ultra": {"tool": "codex", "model": "gpt-x",
                    "efforts": ["low", "medium", "high", "xhigh", "max", "ultra"],
                    "quota_group": "codex"},
    "agy-flash": {"tool": "agy",
                  "model_by_effort": {"medium": "gem-flash-medium", "high": "gem-flash-high"},
                  "quota_group": "agy-gemini"},
    "claude-plain": {"tool": "claude", "model": "sonnet", "tier": "medium",
                     "quota_group": "claude"},
}}


class Fake(BaseHTTPRequestHandler):
    answers = {}
    status = 200
    seen = []

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        Fake.seen.append(body)
        if Fake.status != 200:
            data = json.dumps({"error": "rejected"}).encode()
        else:
            data = json.dumps({"model": "jev-1.13.0", "answers": Fake.answers,
                               "usage": {"input_tokens": 300, "output_tokens": 30}}).encode()
        self.send_response(Fake.status)
        self.send_header("x-typesafe-request-id", "req_core")
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


def answers(choice="devin-swe-2", confidence=0.95, effort="high",
            probabilities=None, complexity=0.4):
    return {"option": {"type": "choice", "choice": choice, "confidence": confidence,
                       "probabilities": probabilities or {choice: 0.9}},
            "effort": {"type": "choice", "choice": effort, "confidence": 0.95,
                       "probabilities": {effort: 0.9}},
            "complexity": {"type": "score", "score": complexity, "confidence": 0.9,
                           "probabilities": {"0": 0.6, "1": 0.3, "2": 0.1}}}


class RoutingCoreTests(unittest.TestCase):
    """In-process: pure functions and the admission APIs on a disposable task file + record dir."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.task_path = self.dir / "T-099-probe.md"
        self.task_path.write_text(TASK, encoding="utf-8")
        self.rt = self.dir / ".runtime"
        self.rt.mkdir()
        opts_path = self.dir / "model-options.json"
        opts_path.write_text(json.dumps(OPTS), encoding="utf-8")
        patcher = patch.object(quota_groups, "OPTIONS", opts_path)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.t = {"id": "T-099", "file": str(self.task_path), "model": "swe-2-high", "effort": None}

    def record(self, **kw):
        rec = {"event": "assessment", "schemaVersion": 1, "task": "T-099", "source": "jev",
               "at": "2026-10-18T00:00:00Z", "band": "high", "status": "ok",
               "requestId": "req_core", "requirementsHash": gate.requirements_hash(TASK),
               "required": {"effort": "high", "complexity": 0.4},
               "selected": {"option": "devin-swe-2", "tool": "devin",
                            "model": "swe-2-high", "effort": None}}
        rec.update(kw)
        route._log("T-099", rec, self.rt)
        return rec

    def with_exception(self, text="Routing exception: approved by the human"):
        self.task_path.write_text(TASK.replace("Resume: none", f"Resume: none\n{text}"),
                                  encoding="utf-8")

    # --- requirements binding -------------------------------------------------
    def test_requirements_hash_ignores_routing_fields_and_binds_the_contract(self):
        h = gate.requirements_hash(TASK)
        routed = TASK.replace("Tool: devin", "Tool: codex") \
                     .replace("Model: swe-2-high", "Model: gpt-x, effort=max") \
                     .replace("Resume: none", "Resume: attempt-2\nBackup Tool: agy\n"
                                            "Backup Model: gem\nRouting exception: human approved")
        self.assertEqual(h, gate.requirements_hash(routed),
                         "Tool/Model/Backup/Routing exception/Resume lines never invalidate an assessment")
        changed = TASK.replace("Add a settings switch.", "Add two switches.")
        self.assertNotEqual(h, gate.requirements_hash(changed),
                            "a changed contract is a different requirement")

    # --- persisted record ------------------------------------------------------
    def test_log_and_history_follow_the_configured_flow_root(self):
        other = self.dir / "relocated" / ".agentflow"
        with patch.object(route, "FLOW_ROOT", other):
            route._log("T-007", {"event": "assessment", "schemaVersion": 1, "task": "T-007",
                                 "status": "ok"})
            self.assertEqual([e["task"] for e in route.history("T-007")], ["T-007"])
            self.assertEqual(route.latest_assessment("T-007")["status"], "ok")
        self.assertTrue((other / "tasks" / ".runtime" / "T-007.route.json").exists())
        self.assertFalse((self.rt / "T-007.route.json").exists())

    def test_history_rejects_malformed_and_foreign_records(self):
        (self.rt / "T-099.route.json").write_text('{"not": "a list"}', encoding="utf-8")
        with self.assertRaises(ValueError):
            route.history("T-099", self.rt)
        (self.rt / "T-099.route.json").write_text(
            json.dumps([{"event": "assessment", "task": "T-123"}]), encoding="utf-8")
        with self.assertRaises(ValueError):
            route.history("T-099", self.rt)
        (self.rt / "T-099.route.json").write_text(
            json.dumps([{"event": "admission", "task": "T-099"}]), encoding="utf-8")
        self.assertIsNone(route.latest_assessment("T-099", self.rt),
                          "a non-assessment event admits nothing")

    # --- adequacy and ordering ---------------------------------------------------
    def test_adequacy_is_capability_and_effort_based(self):
        o = OPTS["options"]["devin-swe-2"]
        self.assertIsNone(route.adequate_reason(o, {"effort": "max", "complexity": 0.4}))
        self.assertIn("effort", route.adequate_reason(o, {"effort": "ultra", "complexity": 0.4}))
        capped = dict(o, max_complexity=1)
        self.assertIn("cap", route.adequate_reason(capped, {"effort": "high", "complexity": 1.8}))
        tiered = OPTS["options"]["claude-plain"]
        self.assertIsNone(route.adequate_reason(tiered, {"effort": "medium"}))
        self.assertIn("effort", route.adequate_reason(tiered, {"effort": "high"}),
                      "an effort-less option reaches only its declared tier")

    def test_resolve_requirement_never_resolves_below(self):
        o = OPTS["options"]["devin-swe-2"]
        self.assertEqual(route.resolve_requirement(o, "high"), ("swe-2-high", None, "high"))
        self.assertEqual(route.resolve_requirement(o, "ultra"), (None, None, None))
        codex = OPTS["options"]["codex-ultra"]
        self.assertEqual(route.resolve_requirement(codex, "low"), ("gpt-x", "low", "low"))

    def test_admission_order_preferred_then_jev_then_recommended(self):
        """Ordering (human, 2026-10-20): preferred CLIs lead; inside each group Jev's probability ranks,
        the 'recommended' list for the assessed tier orders ties and unranked candidates."""
        cfg = {"floor": {"option": "devin-swe-2", "effort": "high"}, "prefer": ["devin"],
               "recommended": {"high": ["agy-flash", "codex-ultra"]}}
        cands = OPTS["options"]
        probs = {"codex-ultra": 0.9, "agy-flash": 0.7, "devin-swe-2": 0.05}
        order = route.admission_order(cands, cfg, probs, "high")
        self.assertEqual(order[0], "devin-swe-2", "the preferred CLI leads even at a low Jev rank")
        self.assertEqual(order[1], "codex-ultra", "Jev ranking orders the non-preferred remainder")
        devins = {"devin-swe-2": cands["devin-swe-2"],
                  "devin-pro": {"tool": "devin", "model": "swe-x", "tier": "high"}}
        order = route.admission_order(devins, cfg, {"devin-pro": 0.9, "devin-swe-2": 0.05}, "high")
        self.assertEqual(order[0], "devin-pro",
                         "inside the preferred CLI Jev's rank picks the model, not the floor option")
        tied = route.admission_order(cands, cfg, {"codex-ultra": 0.5, "agy-flash": 0.5}, "high")
        self.assertLess(tied.index("agy-flash"), tied.index("codex-ultra"),
                        "a probability tie falls to the tier's recommended order")
        unranked = route.admission_order(
            cands, {"prefer": [], "recommended": {"high": ["codex-ultra", "agy-flash"]}}, {}, "high")
        self.assertEqual(unranked[:2], ["codex-ultra", "agy-flash"],
                         "with no Jev ranking and no preference the recommended list orders candidates")

    # --- record-level admission ---------------------------------------------------
    def test_missing_stale_failed_and_low_confidence_are_diagnosable_blocks(self):
        problems, ev = route.assessment_problems(self.t, self.rt)
        self.assertIsNone(ev)
        self.assertIn("no recorded routing assessment", problems[0])
        for status, want in (("blocked", "'blocked'"), ("failed", "'failed'"),
                             ("low-confidence", "'low-confidence'")):
            self.record(status=status, blocked="nothing adequate" if status == "blocked" else None,
                        error="no key" if status == "failed" else None)
            problems, ev = route.assessment_problems(self.t, self.rt)
            self.assertIsNone(ev)
            self.assertIn(want, problems[0])
        self.record(status="ok", requirementsHash="0" * 64)
        problems, ev = route.assessment_problems(self.t, self.rt)
        self.assertIsNone(ev)
        self.assertIn("stale", problems[0])

    def test_malformed_ok_record_is_refused_not_evidence(self):
        """T-194: an 'ok' record that cannot bind anything - no usable requirement, or no TypeSafe
        request id - is malformed evidence and refuses like any other missing record."""
        self.record(required=None)
        problems, ev = route.assessment_problems(self.t, self.rt)
        self.assertIsNone(ev)
        self.assertIn("malformed", problems[0])
        self.record(required={})
        problems, ev = route.assessment_problems(self.t, self.rt)
        self.assertIsNone(ev)
        self.assertIn("malformed", problems[0])
        self.record(requestId=None)
        problems, ev = route.assessment_problems(self.t, self.rt)
        self.assertIsNone(ev)
        self.assertIn("provenance", problems[0])
        # the request id TypeSafe returned also lives under jev.requestId - either form proves it
        self.record(requestId=None, jev={"requestId": "req_meta"})
        problems, ev = route.assessment_problems(self.t, self.rt)
        self.assertEqual(problems, [])

    def test_status_ok_with_a_low_band_is_contradictory_and_refused(self):
        self.record(band="low")
        problems, ev = route.assessment_problems(self.t, self.rt)
        self.assertIsNone(ev)
        self.assertIn("low-confidence", problems[0])

    def test_ok_assessment_gives_jev_evidence(self):
        self.record()
        problems, ev = route.assessment_problems(self.t, self.rt)
        self.assertEqual(problems, [])
        self.assertEqual(ev["source"], "jev")
        self.assertEqual(ev["required"], {"effort": "high", "complexity": 0.4})
        self.assertEqual(ev["selected"]["model"], "swe-2-high")

    def test_routing_exception_never_substitutes_for_evidence(self):
        """T-194/C-01: the header line is an explanatory note - it cannot replace a missing,
        malformed, failed, low-confidence or stale assessment, and refusal names it."""
        self.with_exception()
        cases = []
        problems, ev = route.assessment_problems(self.t, self.rt)
        cases.append(("missing", problems, ev))
        self.record(status="failed", error="no key")
        problems, ev = route.assessment_problems(self.t, self.rt)
        cases.append(("failed", problems, ev))
        self.record(status="low-confidence", band="low")
        problems, ev = route.assessment_problems(self.t, self.rt)
        cases.append(("low-confidence", problems, ev))
        self.record(status="ok", requirementsHash="0" * 64)
        problems, ev = route.assessment_problems(self.t, self.rt)
        cases.append(("stale", problems, ev))
        for name, problems, ev in cases:
            with self.subTest(name=name):
                self.assertIsNone(ev, f"{name}: the exception must not mint evidence")
                self.assertTrue(problems, f"{name}: refused")
                self.assertIn("explanatory note", problems[-1],
                              "the refusal tells why the exception line did not help")

    def test_exception_note_rides_a_valid_admission(self):
        """T-194: with usable Jev evidence the launch is admitted on it, and the header note is
        recorded alongside - visible audit, never the admission's source."""
        self.with_exception()
        self.record()
        problems, ev = route.assessment_problems(self.t, self.rt)
        self.assertEqual(problems, [])
        self.assertEqual(ev["source"], "jev")
        self.assertEqual(ev["exception"], "approved by the human")
        route.log_admission("T-099", ev, self.rt)
        event = route.history("T-099", self.rt)[-1]
        self.assertEqual(event["event"], "admission")
        self.assertEqual(event["source"], "jev")
        self.assertEqual(event["routingException"], "approved by the human")
        self.assertNotIn("overrode", event, "nothing was overridden - the evidence admitted")

    def test_validate_answers_rejects_missing_and_invalid_fields(self):
        """T-214 A-02: missing answer objects, unknown choices, non-0..1 numbers and a missing
        request id are each a named structural problem; a well-formed response passes."""
        names = set(OPTS["options"])
        ok = answers(choice="devin-swe-2")
        self.assertEqual(route.validate_answers(ok, names, {"requestId": "r"}), [])
        cases = [
            ({"effort": {"choice": "high"}, "complexity": {"score": 0.4}},
             "'option' answer is missing"),
            (answers(choice="ghost"), "unknown option choice 'ghost'"),
            (answers(confidence=2.0), "not a finite 0..1"),
            (answers(probabilities={"devin-swe-2": float("nan")}), "not a finite 0..1"),
            ({k: v for k, v in ok.items() if k != "effort"}, "'effort' answer is missing"),
            ({k: v for k, v in ok.items() if k != "complexity"}, "'complexity' answer is missing"),
        ]
        for a, want in cases:
            with self.subTest(want=want):
                problems = route.validate_answers(a, names, {"requestId": "r"})
                self.assertTrue(any(want in p for p in problems),
                                f"expected a problem naming {want!r}, got {problems}")
        self.assertTrue(any("request id" in p
                            for p in route.validate_answers(ok, names, {})))

    # --- resolved-identity admission ---------------------------------------------------
    def test_admission_checks_the_resolved_identity_after_env(self):
        self.record()
        with patch.dict(os.environ, {}, clear=True):
            problems, ev = route.admission(self.t, "devin", self.rt)
        self.assertEqual(problems, [])
        self.assertEqual(ev["admitted"]["tier"], "high")
        self.assertFalse(ev["deviation"], "the launch matches the recorded selection")
        # a stronger model is admitted and the deviation stays visible
        strong = dict(self.t, model="swe-2-max")
        with patch.dict(os.environ, {}, clear=True):
            problems, ev = route.admission(strong, "devin", self.rt)
        self.assertEqual(problems, [])
        self.assertTrue(ev["deviation"])

    def test_header_or_env_downgrade_is_refused(self):
        self.record()
        low = dict(self.t, model="swe-2-medium")
        with patch.dict(os.environ, {}, clear=True):
            problems, ev = route.admission(low, "devin", self.rt)
        self.assertIsNone(ev)
        self.assertIn("below the recorded requirement", problems[0])
        no_model = dict(self.t, model=None)
        with patch.dict(os.environ, {"AGENTFLOW_DEVIN_ARGS": "--model swe-2-medium"}, clear=True):
            problems, ev = route.admission(no_model, "devin", self.rt)
        self.assertIn("below the recorded requirement", problems[0],
                      "an env-injected weaker model cannot slip past the assessment")
        with patch.dict(os.environ, {"AGENTFLOW_DEVIN_ARGS": "--model invented-x"}, clear=True):
            problems, ev = route.admission(no_model, "devin", self.rt)
        self.assertIn("not in model-options.json", problems[0],
                      "an unconfigured model is unverifiable, so it refuses")

    def test_downgrade_with_an_exception_line_is_still_refused(self):
        """T-194/C-02: the header note cannot authorize a weaker resolved identity either -
        env override to a weaker model + 'Routing exception' stays refused."""
        self.record()
        self.with_exception()
        no_model = dict(self.t, model=None)
        with patch.dict(os.environ, {"AGENTFLOW_DEVIN_ARGS": "--model swe-2-medium"}, clear=True):
            problems, ev = route.admission(no_model, "devin", self.rt)
        self.assertTrue(problems)
        self.assertIsNone(ev)
        self.assertIn("below the recorded requirement", problems[0])

    def test_backup_must_meet_the_same_requirement(self):
        self.record()
        env = {"AGENTFLOW_MACHINE_STATE_DIR": str(self.dir / "machine")}
        with patch.dict(os.environ, env, clear=True):
            ok, _ = route.backup_ok("T-099", "devin", "swe-2-high", None, self.rt)
            self.assertTrue(ok)
            ok, reason = route.backup_ok("T-099", "devin", "swe-2-medium", None, self.rt)
            self.assertFalse(ok)
            self.assertIn("below the recorded requirement", reason)
            ok, _ = route.backup_ok("T-099", "agy", "gem-flash-medium", None, self.rt)
            self.assertFalse(ok, "another tool's weaker backup stays ineligible")
            # T-194: a stale record cannot vouch for a changed contract even on an adequate backup
            self.task_path.write_text(TASK.replace("Add a settings switch.",
                                                   "Add a settings switch and a migration."),
                                      encoding="utf-8")
            ok, reason = route.backup_ok("T-099", "devin", "swe-2-high", None, self.rt, t=self.t)
            self.assertFalse(ok)
            self.assertIn("stale", reason)
            self.task_path.write_text(TASK, encoding="utf-8")
            (self.rt / "T-099.route.json").unlink()
            ok, reason = route.backup_ok("T-099", "devin", "swe-2-high", None, self.rt)
            self.assertFalse(ok)
            self.assertIn("no recorded routing assessment", reason)

    def test_backup_ok_consults_the_live_hold_at_call_time(self):
        """The T-075 V-03 gap: a hold appearing after the assessment must refuse the adequate backup."""
        self.record()  # assessed ok before the hold exists
        machine = self.dir / "machine"
        machine.mkdir()
        registry = machine / "registry.json"
        future = time.time() + 3600
        with patch.dict(os.environ, {"AGENTFLOW_MACHINE_STATE_DIR": str(machine)}, clear=True):
            registry.write_text(json.dumps({"limits": {"devin:devin": future}}), encoding="utf-8")
            ok, reason = route.backup_ok("T-099", "devin", "swe-2-high", None, self.rt)
            self.assertFalse(ok, "a post-assessment group hold refuses the adequate backup")
            self.assertIn("limited until", reason)
            registry.write_text(json.dumps({"limits": {"devin": future}}), encoding="utf-8")
            ok, _ = route.backup_ok("T-099", "devin", "swe-2-high", None, self.rt)
            self.assertFalse(ok, "a tool-wide hold on the backup tool also refuses")
            registry.write_text(json.dumps({"limits": {"agy:agy-gemini": future, "codex": future}}),
                                encoding="utf-8")
            ok, _ = route.backup_ok("T-099", "devin", "swe-2-high", None, self.rt)
            self.assertTrue(ok, "a hold on an unrelated group or tool does not block")
            registry.unlink()
            ok, _ = route.backup_ok("T-099", "devin", "swe-2-high", None, self.rt)
            self.assertTrue(ok, "an adequate unheld backup is still admitted")
            ok, reason = route.backup_ok("T-099", "devin", "swe-2-medium", None, self.rt)
            self.assertFalse(ok)
            self.assertIn("below the recorded requirement", reason)

    def test_env_selected_parses_documented_flag_forms(self):
        cases = {"AGENTFLOW_CODEX_ARGS": [("-m gpt-x --effort high", ("gpt-x", "high")),
                                        ("--model=gpt-x --effort=low", ("gpt-x", "low")),
                                        ("-c model_reasoning_effort=xhigh", (None, "xhigh")),
                                        # T-087/D-01: the `--config` alias spellings and the `model`
                                        # key feed the same identity (the T-086 admission bypass)
                                        ("--config model_reasoning_effort=low", (None, "low")),
                                        ("--config=model_reasoning_effort=low", (None, "low")),
                                        ("-c model=gpt-y", ("gpt-y", None)),
                                        ("--config model=gpt-y", ("gpt-y", None)),
                                        ("--config=model=gpt-y", ("gpt-y", None)),
                                        ('--config model="gpt-y" -c other=1', ("gpt-y", None)),
                                        ("--config other=1 --config model_reasoning_effort=xhigh",
                                         (None, "xhigh"))],
                 "AGENTFLOW_DEVIN_ARGS": [("--model swe-2-max", ("swe-2-max", None))]}
        for var, pairs in cases.items():
            tool = var.split("_")[1].lower()
            for args, want in pairs:
                with patch.dict(os.environ, {var: args}, clear=True):
                    self.assertEqual(route.env_selected(tool), want, f"{var}={args}")

    def test_env_selected_last_wins_for_codex_config_keys(self):
        """T-089/G-02: a repeated Codex config key resolves to the value Codex actually applies -
        its ordered override layer replaces the scalar, so the LAST -c/--config occurrence wins;
        the dedicated -m flag layer outranks -c keys regardless of position."""
        cases = [("--config model_reasoning_effort=high --config=model_reasoning_effort=low",
                  (None, "low")),
                 ("-c model_reasoning_effort=high -c model_reasoning_effort=low", (None, "low")),
                 ("-c model_reasoning_effort=low --config model_reasoning_effort=high", (None, "high")),
                 ("-c model=gpt-a --config model=gpt-b", ("gpt-b", None)),
                 ("-c model=gpt-b -m gpt-a", ("gpt-a", None)),
                 ("-m gpt-a -c model=gpt-b", ("gpt-a", None))]
        for args, want in cases:
            with self.subTest(args=args), \
                    patch.dict(os.environ, {"AGENTFLOW_CODEX_ARGS": args}, clear=True):
                self.assertEqual(route.env_selected("codex"), want)

    def test_env_selected_ignores_config_keys_for_other_tools(self):
        """T-089/G-03: -c/--config are Codex spellings; inside another tool's args they are ordinary
        tokens the resolved identity must not read as a model or effort override."""
        for tool in ("devin", "claude", "agy"):
            for args in ("--config model=gpt-6.1-mini", "--config model_reasoning_effort=low",
                         "-c model=gpt-6.1-mini", "--config=model=gpt-6.1-mini"):
                with self.subTest(tool=tool, args=args), \
                        patch.dict(os.environ, {f"AGENTFLOW_{tool.upper()}_ARGS": args}, clear=True):
                    self.assertEqual(route.env_selected(tool), (None, None))


class RoutingRecordTests(unittest.TestCase):
    """End-to-end: route.py in a disposable project persists the schemaVersioned record."""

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
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "p"
        flow = self.root / ".agentflow"
        shutil.copytree(FLOW / "tools", flow / "tools", ignore=shutil.ignore_patterns("__pycache__"))
        (flow / "tasks").mkdir(parents=True)
        (flow / "docs").mkdir()
        (flow / "tasks" / "T-099-probe.md").write_text(TASK, encoding="utf-8")
        self.write_options({})

    def tearDown(self):
        self.tmp.cleanup()

    def write_options(self, extra):
        cfg = {"policy": "floor first", "jev_model": "jev-1.13.0",
               "floor": {"option": "devin-swe-2", "effort": "high"},
               "prefer": ["devin"], "recommended": {"high": ["devin-swe-2"]},
               "options": dict(OPTS["options"])}
        cfg.update(extra)
        (self.root / ".agentflow" / "docs" / "model-options.json").write_text(
            json.dumps(cfg), encoding="utf-8")

    def route(self, *args, key=True):
        env = {k: v for k, v in os.environ.items()
               if not k.startswith(("TYPESAFE_", "AGENTFLOW_"))}
        env["TYPESAFE_BASE_URL"] = f"http://127.0.0.1:{self.server.server_port}"
        env["AGENTFLOW_MACHINE_STATE_DIR"] = self.tmp.name
        env["AGENTFLOW_ROUTE_ASSUME_CLI_AVAILABLE"] = "1"
        if key:
            env["TYPESAFE_API_KEY"] = "test-key-never-printed"
        return subprocess.run([sys.executable, "-X", "utf8",
                               self.root / ".agentflow" / "tools" / "route.py", *args],
                              capture_output=True, text=True, encoding="utf-8", env=env)

    def rec(self, tid="T-099"):
        p = self.root / ".agentflow" / "tasks" / ".runtime" / f"{tid}.route.json"
        return json.loads(p.read_text(encoding="utf-8"))[-1]

    def write_tester(self, tid="T-098", checked="T-099"):
        tester = TASK.replace("# T-099: Probe", f"# {tid}: Check") \
            .replace("Role: developer", "Role: tester") \
            .replace("Depends on: none", f"Depends on: {checked}\nVerifies: {checked} @ " + "a" * 40)
        (self.root / ".agentflow" / "tasks" / f"{tid}-check.md").write_text(tester, encoding="utf-8")

    def test_ok_assessment_persists_the_binding_schema(self):
        Fake.answers = answers(effort="low", probabilities={"devin-swe-2": 0.9, "codex-ultra": 0.1})
        r = self.route("T-099")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        rec = self.rec()
        self.assertEqual((rec["event"], rec["schemaVersion"], rec["status"]),
                         ("assessment", 1, "ok"))
        self.assertEqual(rec["requirementsHash"], gate.requirements_hash(TASK))
        self.assertEqual(rec["required"]["effort"], "high",
                         "the project floor lifts Jev's 'low', never lowers it")
        self.assertEqual(rec["floor"]["option"], "devin-swe-2")
        self.assertEqual(rec["recommended"], ["devin-swe-2"],
                         "the record names the fallback order applied for the assessed tier")
        self.assertEqual(rec["selected"]["model"], "swe-2-high")
        self.assertEqual(rec["jev"]["requestId"], "req_core")
        self.assertEqual(rec["requestId"], "req_core")
        self.assertIn("availability", rec)
        self.assertIn("claude-plain", rec["inadequate"])

    def test_preferred_cli_beats_a_higher_ranked_other_cli(self):
        Fake.answers = answers(choice="codex-ultra",
                               probabilities={"codex-ultra": 0.9, "devin-swe-2": 0.1})
        r = self.route("T-099")
        self.assertEqual(r.returncode, 4, r.stdout + r.stderr)
        rec = self.rec()
        self.assertEqual(rec["choice"], "devin-swe-2")
        self.assertEqual(rec["jevChoice"], "codex-ultra")
        self.assertIn("policy order", rec["selectionReason"])
        self.assertEqual(rec["band"], "medium",
                         "the policy-preferred pick at 10% never borrows the top answer's confidence")
        self.assertIn("not an automatic choice", rec["selectionReason"])

    def test_nothing_adequate_is_a_blocked_record_not_a_pick(self):
        self.write_options({"options": {"devin-swe-2": OPTS["options"]["devin-swe-2"],
                                        "claude-plain": OPTS["options"]["claude-plain"]},
                            "floor": {"option": "devin-swe-2", "effort": "high"},
                            "prefer": []})
        Fake.answers = answers(choice="devin-swe-2", effort="ultra")
        r = self.route("T-099")
        self.assertEqual(r.returncode, 5, r.stdout + r.stderr)
        rec = self.rec()
        self.assertEqual(rec["status"], "blocked")
        self.assertIn("no option meets the requirement", rec["blocked"])
        self.assertIn("devin-swe-2", rec["inadequate"], "the record names why each option failed")

    def test_low_confidence_and_failed_are_persisted_not_silent(self):
        Fake.answers = answers(confidence=0.4)
        r = self.route("T-099")
        self.assertEqual(r.returncode, 3)
        self.assertEqual(self.rec()["status"], "low-confidence")
        r = self.route("T-099", key=False)
        self.assertEqual(r.returncode, 3)
        rec = self.rec()
        self.assertEqual(rec["status"], "failed")
        self.assertIn("no TypeSafe key", rec["error"])
        self.assertIn("requirementsHash", rec, "even a failed assessment binds the contract")

    def test_a_held_adequate_option_is_diagnosed_not_used(self):
        registry = Path(self.tmp.name) / "registry.json"
        registry.write_text(json.dumps({"limits": {"codex": time.time() + 3600}}), encoding="utf-8")
        # a held option is not offered to Jev at all: the answer names an offered one
        Fake.answers = answers(choice="devin-swe-2",
                               probabilities={"devin-swe-2": 0.9, "codex-ultra": 0.1})
        r = self.route("T-099")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        rec = self.rec()
        self.assertEqual(rec["choice"], "devin-swe-2")
        self.assertIn("codex-ultra", rec["excluded"])
        self.assertIn("codex-ultra", rec["adequateHeld"],
                      "the adequate-but-held option is named so a blocked launch knows what it waits on")
        self.assertIn("limited until", rec["adequateHeld"]["codex-ultra"])

    def test_tester_of_a_preferred_cli_task_keeps_and_selects_it(self):
        """K-02: the checked task ran on devin and devin is the configured preferred CLI - the
        independence exclusion does not remove the adequate devin option, so a fresh assessment
        can select it (independence = the fresh session on the isolated checkout, not the CLI)."""
        self.write_tester()  # checks T-099, whose Tool is devin
        Fake.answers = answers(choice="codex-ultra",
                               probabilities={"codex-ultra": 0.9, "devin-swe-2": 0.1})
        r = self.route("T-098")
        self.assertEqual(r.returncode, 4, r.stdout + r.stderr)
        rec = self.rec("T-098")
        self.assertIn("devin-swe-2", rec["eligibleOptions"])
        self.assertNotIn("kept off devin", json.dumps(rec["excluded"]))
        self.assertEqual((rec["choice"], rec["tool"]), ("devin-swe-2", "devin"))
        self.assertEqual(rec["jevChoice"], "codex-ultra")
        self.assertEqual(rec["band"], "medium",
                         "the divergent preferred pick is confirmed-not-automatic, not high")
        self.assertIn("claude-plain", rec["inadequate"], "adequacy still rules for the tester")

    def test_a_live_hold_still_removes_the_preferred_option_for_a_tester(self):
        """K-02: prefer spares the option from the independence exclusion, not from an observed
        hold - a held devin group still excludes it and lands it in adequateHeld."""
        self.write_tester()
        registry = Path(self.tmp.name) / "registry.json"
        registry.write_text(json.dumps({"limits": {"devin": time.time() + 3600}}), encoding="utf-8")
        Fake.answers = answers(choice="codex-ultra",
                               probabilities={"codex-ultra": 0.9, "devin-swe-2": 0.1})
        r = self.route("T-098")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        rec = self.rec("T-098")
        self.assertIn("limited until", rec["excluded"]["devin-swe-2"])
        self.assertIn("devin-swe-2", rec["adequateHeld"])
        self.assertEqual(rec["choice"], "codex-ultra")

    def test_tester_of_a_nonpreferred_cli_is_still_excluded_then_reincluded(self):
        """K-02: prefer is devin only - a tester checking a codex task is still kept off codex
        while another tool is eligible, and codex comes back when nothing else remains."""
        checked = TASK.replace("T-099", "T-097").replace("Tool: devin", "Tool: codex") \
            .replace("Model: swe-2-high", "Model: gpt-x")
        (self.root / ".agentflow" / "tasks" / "T-097-probe.md").write_text(checked, encoding="utf-8")
        self.write_tester(checked="T-097")
        Fake.answers = answers(choice="devin-swe-2",
                               probabilities={"devin-swe-2": 0.9, "codex-ultra": 0.1})
        r = self.route("T-098")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        rec = self.rec("T-098")
        self.assertNotIn("codex-ultra", rec["eligibleOptions"])
        self.assertIn("kept off codex", rec["excluded"]["codex-ultra"])
        self.assertEqual(rec["choice"], "devin-swe-2")
        self.write_options({"options": {"codex-ultra": OPTS["options"]["codex-ultra"]}})
        Fake.answers = answers(choice="codex-ultra", probabilities={"codex-ultra": 0.9})
        r = self.route("T-098")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        rec = self.rec("T-098")
        self.assertIn("codex-ultra", rec["eligibleOptions"])
        self.assertNotIn("codex-ultra", rec["excluded"])

    def test_stale_contract_makes_the_record_refuse_admission(self):
        Fake.answers = answers()
        r = self.route("T-099")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.task_path = self.root / ".agentflow" / "tasks" / "T-099-probe.md"
        self.task_path.write_text(TASK.replace("Add a settings switch.", "Add two switches."),
                                  encoding="utf-8")
        t = {"id": "T-099", "file": str(self.task_path), "model": "swe-2-high", "effort": None}
        problems, ev = route.assessment_problems(t, self.root / ".agentflow" / "tasks" / ".runtime")
        self.assertIsNone(ev)
        self.assertIn("stale", problems[0])

    def test_low_confidence_first_candidate_rotates_to_adequate_alternative(self):
        """When the top candidate in order has low confidence (e.g. variable effort uncertainty),
        route evaluates subsequent adequate candidates in policy order and rotates to one with confidence >= LOW."""
        opts = dict(OPTS)
        opts["options"] = dict(OPTS["options"])
        opts["options"]["devin-fixed"] = {"tool": "devin", "model": "fixed-sol", "tier": "high", "quota_group": "devin"}
        self.write_options(opts)
        Fake.answers = {
            "option": {"choice": "devin-swe-2", "confidence": 0.92,
                       "probabilities": {"devin-swe-2": 0.6, "devin-fixed": 0.4}},
            "effort": {"choice": "high", "confidence": 0.42},
            "complexity": {"score": 1.0, "confidence": 0.9},
        }
        r = self.route("T-099")
        self.assertEqual(r.returncode, 4, r.stdout + r.stderr)
        rec = self.rec("T-099")
        self.assertEqual(rec["status"], "ok")
        self.assertEqual(rec["choice"], "devin-fixed")
        self.assertIn("devin-swe-2 has low confidence", rec["selectionReason"])
        self.assertEqual(rec["band"], "medium",
                         "a rotated-to pick Jev priced at 40% is confirmed-not-automatic")
        self.assertIn("not an automatic choice", rec["selectionReason"])

    def test_an_invalid_response_is_a_persisted_failure_not_a_pick(self):
        """T-214 A-02: a structurally invalid Jev response - here a choice that was never
        offered - is recorded 'failed' with the named problems, selects nothing and can
        never be admission evidence."""
        Fake.answers = answers(choice="no-such-option")
        r = self.route("T-099")
        self.assertEqual(r.returncode, 3)
        rec = self.rec()
        self.assertEqual(rec["status"], "failed")
        self.assertIn("unknown option choice 'no-such-option'", rec["error"])
        self.assertNotIn("selected", rec)
        self.assertIn("requirementsHash", rec, "even a failed assessment binds the contract")
        t = {"id": "T-099",
             "file": str(self.root / ".agentflow" / "tasks" / "T-099-probe.md"),
             "model": "swe-2-high", "effort": None}
        problems, ev = route.assessment_problems(
            t, self.root / ".agentflow" / "tasks" / ".runtime")
        self.assertIsNone(ev)
        self.assertIn("'failed'", problems[0])

    def test_a_dismissed_preferred_pick_is_confirmed_not_automatic(self):
        """T-215 A-01: a policy-preferred candidate Jev priced at ~1% keeps its place in the
        order, but the band is capped at medium - only an explicit --confirm applies it,
        never the high-confidence automatic path."""
        Fake.answers = answers(choice="codex-ultra",
                               probabilities={"codex-ultra": 0.9, "devin-swe-2": 0.01})
        r = self.route("T-099")
        self.assertEqual(r.returncode, 4, r.stdout + r.stderr)
        rec = self.rec()
        self.assertEqual((rec["choice"], rec["jevChoice"]), ("devin-swe-2", "codex-ultra"))
        self.assertEqual(rec["band"], "medium")
        self.assertEqual(rec["selectedProbability"], 0.01)
        self.assertEqual(rec["status"], "ok")
        self.assertIn("not an automatic choice", rec["selectionReason"])
        r = self.route("T-099", "--confirm")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("Tool: devin", (self.root / ".agentflow" / "tasks" / "T-099-probe.md")
                      .read_text(encoding="utf-8"))

    def test_a_divergent_pick_never_borrows_the_top_answers_confidence(self):
        """T-225 C-07: at 1%, 2% or 4% alike - or any price whose own band is below high - a
        policy-selected candidate that is not Jev's pick lands in the medium band: the explicit
        --confirm stays the way in, the high-confidence automatic path never applies it."""
        for top, sel, jev_conf in ((0.99, 0.01, 0.98), (0.98, 0.02, 0.96), (0.96, 0.04, 0.92)):
            with self.subTest(selected_probability=sel):
                Fake.answers = answers(choice="codex-ultra", confidence=jev_conf,
                                       probabilities={"codex-ultra": top, "devin-swe-2": sel})
                r = self.route("T-099")
                self.assertEqual(r.returncode, 4, r.stdout + r.stderr)
                rec = self.rec()
                self.assertEqual((rec["choice"], rec["jevChoice"]),
                                 ("devin-swe-2", "codex-ultra"))
                self.assertEqual(rec["status"], "ok")
                self.assertEqual(rec["band"], "medium")
                self.assertAlmostEqual(rec["selectedProbability"], sel)
                self.assertAlmostEqual(rec["confidence"], 0.5,
                                       msg="the pick's own ~nothing price floors it at the medium band")
                self.assertIn("not an automatic choice", rec["selectionReason"])


if __name__ == "__main__":
    unittest.main()
