"""Dashboard pages: English labels, Verifies-based tester links, demo fixture safety."""
import contextlib
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch

FLOW = Path(__file__).resolve().parents[1]

spec = importlib.util.spec_from_file_location("workflow_dashboard", FLOW / "dashboard" / "build.py")
dashboard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dashboard)

snap_spec = importlib.util.spec_from_file_location("workflow_dashboard_snapshot",
                                                   FLOW / "dashboard" / "snapshot.py")
snapshot = importlib.util.module_from_spec(snap_spec)
snap_spec.loader.exec_module(snapshot)

sys.path.insert(0, str(FLOW / "tools"))
import run_task  # noqa: E402

DEV = """# T-001: Change something
Role: developer
Tool: codex
Independent check: tester
## Goal
Demo goal.
## Result
Outcome: completed
Change: 9f00dc1
"""

TESTER = """# T-002: Verify the delivery of T-001 by hand
Role: tester
Tool: devin
Verifies: T-003 @ deadbee
## Goal
Demo goal.
## Result
Outcome: completed
Verdict: fail
"""

OTHER = """# T-003: Another change
Role: developer
Tool: codex
Independent check: none - local
## Goal
Demo goal.
## Result
Outcome: completed
Change: abc1234
"""

ROW = {"ID": "", "Title": "", "Stage": "1", "Role": "", "Tool": "", "Status": "done",
       "Depends on": "", "Commit / artifact": "", "Notes": "", "Updated": "2026-10-16"}


def row(tid, title, role, status="done", commit=""):
    r = dict(ROW)
    r.update({"ID": tid, "Title": title, "Role": role, "Status": status, "Commit / artifact": commit})
    return r


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        (self.base / "T-001-dev.md").write_text(DEV, encoding="utf-8")
        (self.base / "T-002-check.md").write_text(TESTER, encoding="utf-8")
        (self.base / "T-003-other.md").write_text(OTHER, encoding="utf-8")
        self.files = {"T-001": self.base / "T-001-dev.md",
                      "T-002": self.base / "T-002-check.md",
                      "T-003": self.base / "T-003-other.md"}
        self.rows = [row("T-001", "Change something", "developer", commit="9f00dc1"),
                     row("T-002", "Verify the delivery of T-001 by hand", "tester"),
                     row("T-003", "Another change", "developer", commit="abc1234")]

    def tearDown(self):
        self.temp.cleanup()

    def tasks(self):
        with patch.object(dashboard, "ROOT", self.base), patch.object(dashboard, "OUT", self.base / "out"):
            tasks, goal_text = dashboard.build_tasks(self.rows, self.files, {}, {})
            dashboard.link_checks(tasks)
        return tasks

    def test_check_edge_uses_verifies_not_title(self):
        """The tester title names T-001 but Verifies names T-003: only T-003 is checked."""
        tasks = self.tasks()
        self.assertEqual(tasks["T-001"]["checkedBy"], [])
        self.assertEqual(tasks["T-001"]["check"], "Tester required, no report")
        checked = tasks["T-003"]["checkedBy"]
        self.assertEqual([c["id"] for c in checked], ["T-002"])
        edges = dashboard.check_edges(tasks)
        self.assertEqual(edges, [{"from": "T-002", "to": "T-003", "kind": "check",
                                  "sha": "deadbee", "stale": True}])

    def test_stale_checker_link_is_flagged(self):
        tasks = self.tasks()
        c = tasks["T-003"]["checkedBy"][0]
        self.assertEqual(c["sha"], "deadbee")
        self.assertTrue(c["stale"])  # verifies deadbee, current commit abc1234
        self.assertIn("stale link", tasks["T-003"]["check"])

    def test_fresh_sha_is_not_stale(self):
        with patch.object(dashboard, "ROOT", self.base), patch.object(dashboard, "OUT", self.base / "out"):
            tasks, _ = dashboard.build_tasks(self.rows, self.files, {}, {})
        tasks["T-003"]["verifies"] = None
        tasks["T-002"]["verifies"] = {"task": "T-003", "sha": "abc1234"}
        dashboard.link_checks(tasks)
        self.assertFalse(tasks["T-003"]["checkedBy"][0]["stale"])

    def test_verdict_stays_separate_from_status_and_outcome(self):
        """A fail verdict is a valid negative report: status/outcome/check are three fields."""
        tasks = self.tasks()
        tester = tasks["T-002"]
        self.assertEqual(tester["status"], "Done")
        self.assertEqual(tester["result"], "Completed by worker")
        self.assertEqual(tester["verdict"], "fail")
        self.assertEqual(tasks["T-003"]["check"], "Tester: fail (stale link)")

    def test_machine_key_kept_next_to_display_status(self):
        tasks = self.tasks()
        self.assertEqual(tasks["T-001"]["status"], "Done")
        self.assertEqual(tasks["T-001"]["statusKey"], "done")

    def test_demo_graph_is_deterministic_marked_and_isolated(self):
        g1, _, _ = dashboard.demo_graph()
        g2, _, _ = dashboard.demo_graph()
        self.assertEqual(json.dumps(g1, sort_keys=True), json.dumps(g2, sort_keys=True))
        self.assertTrue(g1["demo"])
        self.assertEqual(g1["project"], "demo-project")
        self.assertTrue(all(t["notes"] == "DEMO DATA row" for t in g1["tasks"]))
        page = dashboard.render("template.html").replace("__PROJECT__", g1["project"]).replace(
            "__DATA__", json.dumps(g1, ensure_ascii=False))
        self.assertIn("DEMO DATA", page)

    def test_english_labels_in_both_pages(self):
        g, _, _ = dashboard.demo_graph()
        for tpl in ("template.html", "graph_template.html", "roadmap_template.html",
                    "roadmap.js", "roadmap.css", "filterbar.js"):
            src = (dashboard.HERE / tpl).read_text(encoding="utf-8")
            self.assertNotRegex(src, r"[А-Яа-я]", tpl)
        common = (dashboard.HERE / "common.js").read_text(encoding="utf-8")
        cyr_lines = [l for l in common.split("\n") if re.search(r"[А-Яа-я]", l)]
        self.assertEqual(len(cyr_lines), 1)  # only the char class of the rich() field-name regex
        self.assertIn("rich", cyr_lines[0])
        for t in g["tasks"]:
            self.assertIn(t["status"], dashboard.STATUS_EN.values())

    def test_metrics_present_in_payload(self):
        g, _, _ = dashboard.demo_graph()
        self.assertIn("firstPassGateRate", g["metrics"])
        self.assertIn("definitions", g["metrics"])
        self.assertIsNone(g["metrics"]["cost"])

    def test_main_demo_writes_only_out(self):
        out = self.base / "out"
        with patch.object(dashboard, "OUT", out), contextlib.redirect_stdout(io.StringIO()):
            dashboard.main(["--demo"])
        self.assertTrue((out / "index.html").exists())
        self.assertTrue((out / "graph.html").exists())
        self.assertTrue((out / "roadmap.html").exists())
        index = (out / "index.html").read_text(encoding="utf-8")
        self.assertIn("DEMO DATA", index)


class SnapshotTests(unittest.TestCase):
    """T-269: a saved version covers all three views - every template, shared asset
    and built page - and reports missing pieces instead of shipping them silently."""

    VIEWS = {"index.html": "template.html", "graph.html": "graph_template.html",
             "roadmap.html": "roadmap_template.html"}

    def view_sources(self, tpl_name):
        """files build.render() inlines into one page: the template + its /*MARKER*/ assets"""
        src = (dashboard.HERE / tpl_name).read_text(encoding="utf-8")
        files = {tpl_name}
        for marker in re.findall(r"/\*([A-Z_]+)\*/", src):
            name, ext = marker.rsplit("_", 1)
            files.add(f"{name.lower()}.{ext.lower()}")
        return files

    def fixture(self, base):
        src, vers = base / "dash", base / "vers"
        out = src / "out"
        out.mkdir(parents=True)
        for f in snapshot.SOURCES:
            (src / f).write_text(f"/* {f} */", encoding="utf-8")
        for f in snapshot.PAGES:
            (out / f).write_text(f"<!-- {f} -->", encoding="utf-8")
        return src, out, vers

    def save(self, src, out, vers, name):
        buf = io.StringIO()
        with patch.object(snapshot, "HERE", src), patch.object(snapshot, "OUT", out), \
             patch.object(snapshot, "VERS", vers), contextlib.redirect_stdout(buf):
            d = snapshot.save(name)
        return d, buf.getvalue()

    def test_snapshot_covers_every_view_source_and_page(self):
        with tempfile.TemporaryDirectory() as td:
            src, out, vers = self.fixture(Path(td))
            d, log = self.save(src, out, vers, "complete")
            self.assertNotIn("missing", log)
            self.assertEqual({p.name for p in d.iterdir()},
                             set(snapshot.SOURCES) | set(snapshot.PAGES) | {"NOTE.txt"})
            for tpl in self.VIEWS.values():
                self.assertEqual((d / tpl).read_text(encoding="utf-8"),
                                 (src / tpl).read_text(encoding="utf-8"), tpl)

    def test_snapshot_set_matches_what_each_live_view_renders(self):
        """same template/asset set across all three views: nothing a view references
        can be dropped from the snapshot list without this test noticing."""
        for page, tpl in self.VIEWS.items():
            self.assertIn(page, snapshot.PAGES, page)
            missing = self.view_sources(tpl) - set(snapshot.SOURCES)
            self.assertEqual(missing, set(), f"{tpl} references {sorted(missing)} not in SOURCES")
        self.assertIn("build.py", snapshot.SOURCES)

    def test_missing_source_and_page_are_reported(self):
        with tempfile.TemporaryDirectory() as td:
            src, out, vers = self.fixture(Path(td))
            (src / "roadmap_template.html").unlink()
            (out / "roadmap.html").unlink()
            d, log = self.save(src, out, vers, "gap")
            self.assertIn("roadmap_template.html", log)
            self.assertIn("out/roadmap.html", log)
            self.assertIn("roadmap_template.html", (d / "NOTE.txt").read_text(encoding="utf-8"))
            self.assertFalse((d / "roadmap_template.html").exists())

    def test_restore_replays_version_and_notes_every_skipped_file(self):
        """D-05: a pre-roadmap version restores the files it holds, leaves the
        roadmap files it lacks at their current content and says so per file."""
        with tempfile.TemporaryDirectory() as td:
            src, out, vers = self.fixture(Path(td))
            (src / "build.py").write_text("# stub build\n", encoding="utf-8")
            old = vers / "v1-pre-roadmap"
            old.mkdir(parents=True)
            skipped = [f for f in snapshot.SOURCES if f.startswith("roadmap")]
            for f in snapshot.SOURCES:
                if f not in skipped:
                    (old / f).write_text("# stub build\n" if f == "build.py"
                                         else f"/* old {f} */", encoding="utf-8")
            before = {f: (src / f).read_text(encoding="utf-8") for f in skipped}
            buf = io.StringIO()
            with patch.object(snapshot, "HERE", src), patch.object(snapshot, "OUT", out), \
                 patch.object(snapshot, "VERS", vers), contextlib.redirect_stdout(buf):
                snapshot.restore("v1")
            log = buf.getvalue()
            self.assertEqual(log.count("left unchanged:"), len(skipped))
            for f in skipped:
                self.assertIn(f"left unchanged: {f}", log)
                self.assertEqual((src / f).read_text(encoding="utf-8"), before[f], f)
            self.assertEqual((src / "common.css").read_text(encoding="utf-8"),
                             "/* old common.css */")
            self.assertIn("restored from v1-pre-roadmap", log)
            before_restore = next(vers.glob("v*-before-restore"))
            self.assertEqual((before_restore / "common.css").read_text(encoding="utf-8"),
                             "/* common.css */")

    def test_corrupt_snapshot_is_refused_before_any_live_change(self):
        """T-270: a version holding no restorable sources or a truncated asset is
        refused before a single live file is replaced or a backup is saved."""
        with tempfile.TemporaryDirectory() as td:
            src, out, vers = self.fixture(Path(td))
            live_src = {f: (src / f).read_text(encoding="utf-8") for f in snapshot.SOURCES}
            live_out = {f: (out / f).read_text(encoding="utf-8") for f in snapshot.PAGES}
            empty = vers / "v1-empty"
            empty.mkdir(parents=True)
            (empty / "NOTE.txt").write_text("broken copy", encoding="utf-8")
            trunc = vers / "v2-truncated"
            trunc.mkdir()
            for f in snapshot.SOURCES:
                (trunc / f).write_text(f"/* old {f} */", encoding="utf-8")
            (trunc / "common.css").write_text("", encoding="utf-8")  # truncated to zero bytes
            for name in ("v1", "v2"):
                with patch.object(snapshot, "HERE", src), patch.object(snapshot, "OUT", out), \
                     patch.object(snapshot, "VERS", vers), contextlib.redirect_stdout(io.StringIO()), \
                     self.assertRaises(SystemExit) as cm:
                    snapshot.restore(name)
                self.assertTrue(cm.exception.code)
            for f, text in live_src.items():
                self.assertEqual((src / f).read_text(encoding="utf-8"), text, f)
            for f, text in live_out.items():
                self.assertEqual((out / f).read_text(encoding="utf-8"), text, f)
            self.assertFalse(list(vers.glob("v*-before-restore")))
            self.assertFalse(list(src.glob(".restore-*")))

    def test_snapshot_read_error_in_staging_never_touches_live(self):
        """T-270: a snapshot file that stops copying mid-staging fails before the
        first live write - the dashboard keeps the complete old state."""
        with tempfile.TemporaryDirectory() as td:
            src, out, vers = self.fixture(Path(td))
            old = vers / "v1-old"
            old.mkdir(parents=True)
            for f in snapshot.SOURCES:
                (old / f).write_text(f"/* old {f} */", encoding="utf-8")
            live_src = {f: (src / f).read_text(encoding="utf-8") for f in snapshot.SOURCES}
            live_out = {f: (out / f).read_text(encoding="utf-8") for f in snapshot.PAGES}
            real_copy = shutil.copy2

            def flaky(s, d, *a, **kw):
                if Path(s).parent == old:
                    raise OSError("injected read error")
                return real_copy(s, d, *a, **kw)

            with patch.object(snapshot, "HERE", src), patch.object(snapshot, "OUT", out), \
                 patch.object(snapshot, "VERS", vers), contextlib.redirect_stdout(io.StringIO()), \
                 patch.object(snapshot.shutil, "copy2", flaky), self.assertRaises(OSError):
                snapshot.restore("v1")
            for f, text in live_src.items():
                self.assertEqual((src / f).read_text(encoding="utf-8"), text, f)
            for f, text in live_out.items():
                self.assertEqual((out / f).read_text(encoding="utf-8"), text, f)
            self.assertFalse(list(src.glob(".restore-*")))

    def test_write_error_mid_apply_rolls_back_to_complete_old_state(self):
        """T-270: a write error on the third replaced file leaves every live
        source and built page at its previous content - never half old half new."""
        with tempfile.TemporaryDirectory() as td:
            src, out, vers = self.fixture(Path(td))
            old = vers / "v1-old"
            old.mkdir(parents=True)
            for f in snapshot.SOURCES:
                (old / f).write_text(f"/* old {f} */", encoding="utf-8")
            live_src = {f: (src / f).read_text(encoding="utf-8") for f in snapshot.SOURCES}
            live_out = {f: (out / f).read_text(encoding="utf-8") for f in snapshot.PAGES}
            real_copy = shutil.copy2
            applied = []

            def flaky(s, d, *a, **kw):
                if Path(d).parent == src:  # only writes into the live dashboard count
                    applied.append(d)
                    if len(applied) == 3:
                        raise OSError("injected write error")
                return real_copy(s, d, *a, **kw)

            with patch.object(snapshot, "HERE", src), patch.object(snapshot, "OUT", out), \
                 patch.object(snapshot, "VERS", vers), contextlib.redirect_stdout(io.StringIO()), \
                 patch.object(snapshot.shutil, "copy2", flaky), self.assertRaises(OSError):
                snapshot.restore("v1")
            self.assertEqual(len(applied), 3)  # the failure really struck mid-apply
            for f, text in live_src.items():
                self.assertEqual((src / f).read_text(encoding="utf-8"), text, f)
            for f, text in live_out.items():
                self.assertEqual((out / f).read_text(encoding="utf-8"), text, f)
            self.assertFalse(list(src.glob(".restore-*")))

    def test_build_error_after_apply_rolls_back_to_complete_old_state(self):
        """T-270: build.py failing after the sources were swapped puts the old
        sources and the old built pages back, so no mixed version stays live."""
        with tempfile.TemporaryDirectory() as td:
            src, out, vers = self.fixture(Path(td))
            old = vers / "v1-old"
            old.mkdir(parents=True)
            for f in snapshot.SOURCES:
                (old / f).write_text("# stub build\n" if f == "build.py"
                                     else f"/* old {f} */", encoding="utf-8")
            live_src = {f: (src / f).read_text(encoding="utf-8") for f in snapshot.SOURCES}
            live_out = {f: (out / f).read_text(encoding="utf-8") for f in snapshot.PAGES}
            boom = subprocess.CalledProcessError(1, "build.py")
            with patch.object(snapshot, "HERE", src), patch.object(snapshot, "OUT", out), \
                 patch.object(snapshot, "VERS", vers), contextlib.redirect_stdout(io.StringIO()), \
                 patch.object(snapshot.subprocess, "run", side_effect=boom), \
                 self.assertRaises(subprocess.CalledProcessError):
                snapshot.restore("v1")
            for f, text in live_src.items():
                self.assertEqual((src / f).read_text(encoding="utf-8"), text, f)
            for f, text in live_out.items():
                self.assertEqual((out / f).read_text(encoding="utf-8"), text, f)
            self.assertFalse(list(src.glob(".restore-*")))

    def test_usage_lines_point_at_agentsflower(self):
        """D-06: no stale pre-rename .agentflow/ path survives in the usage doc."""
        self.assertNotIn(".agentflow/", snapshot.__doc__)
        self.assertIn(".agentsflower/dashboard/", snapshot.__doc__)


PLAN_FIXTURE = """# Project Plan

## Roadmap

### Stage 6. Public release

Status: current.

Exit criteria: packaged CLI and CI on three OSes;
publication is done by the human.

### Stage 1. Team layer

Status: closed (1.2.0).

Exit criteria: roles, Task Files, ledger on a live project.

### Stage 5. Structured stage

Status: planned.

Exit criteria:
- S5-E1: scenarios pass
  evidence: state=pass; label="recorded pass"; provenance="gate verify record"; recorded=2026-10-20; artifact=abc1234; ref=README.md
- S5-E2: external CI green
  evidence: state=fail; external=true; ref=https://ci.invalid/run/7; recorded=2026-10-20
- S5-E3: pending item
- loose prose bullet stays text

Recurring: periodic audit
an ongoing declaration; a completed cycle never closes the stage
- cycle-2026-10-01: completed; recorded=2026-10-01; ref=README.md; note="first cycle"

References:
- old audit file; note="outside this repo"

### Stage 2. Fenced away

Status: closed.

```text
### Stage 9. Not a stage
Status: current.
```

#### deeper heading inside the stage body
Exit criteria: still read after a level-4 heading.

### Stage 3 (odd heading)

Status: closed.

### Stage 8

Status: closed.

### Stage 7. Duplicated

Status: closed.

### Stage 7. Duplicated again

Status: current.
"""


def fake_task(tid, stage, status="done"):
    return {"id": tid, "stage": stage, "status": dashboard.STATUS_EN[status],
            "statusKey": status, "checkedBy": [], "reportCommit": None, "commit": ""}


class PlanParserTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def join(self, stages, problems):
        with patch.object(dashboard, "ROOT", self.base), patch.object(dashboard, "OUT", self.base / "out"):
            return dashboard.join_stages(stages, problems, {})

    def test_source_order_and_raw_text_preserved(self):
        stages, problems = dashboard.parse_plan(PLAN_FIXTURE)
        self.assertEqual([s["id"] for s in stages], ["6", "1", "5", "2", "8", "7", "7"])
        s6 = stages[0]
        self.join(stages, problems)
        self.assertEqual(s6["ordinal"], 0)
        self.assertEqual(s6["title"], "Public release")
        self.assertEqual(s6["declaredRaw"], "current.")
        self.assertEqual(s6["declared"], "Current")
        self.assertTrue(s6["exitCriteria"].startswith("Exit criteria: packaged CLI"))
        self.assertIn("publication is done by the human.", s6["exitCriteria"])  # multiline verbatim
        self.assertGreater(s6["line"], 0)
        self.assertEqual(s6["source"], dashboard.PLAN_REL)

    def test_fenced_code_and_heading_boundaries(self):
        stages, _ = dashboard.parse_plan(PLAN_FIXTURE)
        self.assertNotIn("9", [s["id"] for s in stages])  # heading inside ``` fence is opaque
        s2 = next(s for s in stages if s["id"] == "2")
        self.join(stages, [])
        self.assertEqual(s2["exitCriteria"], "Exit criteria: still read after a level-4 heading.")
        self.assertEqual(s2["declared"], "Closed")

    def test_malformed_and_duplicate_headings_are_diagnosed(self):
        stages, problems = dashboard.parse_plan(PLAN_FIXTURE)
        self.assertNotIn("3", [s["id"] for s in stages])  # '### Stage 3 (odd heading)' has no separator
        s8 = next(s for s in stages if s["id"] == "8")    # '### Stage 8' - id only, no title
        self.assertIsNone(s8["title"])
        self.assertTrue(any("unrecognized stage heading" in p for p in problems))
        self.assertTrue(any("has no title" in p for p in problems))
        self.join(stages, problems)
        dups = [s for s in stages if s["id"] == "7"]
        self.assertTrue(all(s["duplicate"] for s in dups))
        self.assertTrue(any("duplicate stage id '7'" in p for p in problems))

    def test_undecodable_plan_is_a_diagnostic_not_a_crash(self):
        """T-106 V-02 repro: non-UTF-8 plan bytes degrade like a missing plan."""
        plan = self.base / "project-plan.md"
        plan.write_bytes(b"\xff\xfe")
        problems = []
        with patch.object(dashboard, "PLAN", plan):
            self.assertIsNone(dashboard.read_plan(problems))
            with patch.object(Path, "read_text", side_effect=ValueError("weird plan bytes")):
                self.assertIsNone(dashboard.read_plan(problems))
        self.assertEqual(len(problems), 2)
        self.assertTrue(all("unreadable" in p for p in problems))


class StageJoinTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        (self.base / "README.md").write_text("x", encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def join(self, tasks):
        stages, self.problems = dashboard.parse_plan(PLAN_FIXTURE)
        with patch.object(dashboard, "ROOT", self.base), patch.object(dashboard, "OUT", self.base / "out"):
            stages, unmapped = dashboard.join_stages(stages, self.problems, tasks)
        return stages, unmapped

    def test_counts_denominator_and_no_percentage(self):
        tasks = {"T-1": fake_task("T-1", "5", "done"), "T-2": fake_task("T-2", "5", "in progress"),
                 "T-3": fake_task("T-3", "5", "rejected"), "T-4": fake_task("T-4", "6", "done")}
        stages, unmapped = self.join(tasks)
        s5 = next(s for s in stages if s["id"] == "5")
        self.assertEqual(s5["taskIds"], ["T-1", "T-2", "T-3"])
        self.assertEqual(s5["counts"]["total"], 3)
        self.assertEqual(s5["counts"]["accepted"], 1)
        self.assertEqual(s5["counts"]["active"], 1)
        self.assertEqual(s5["counts"]["rejected"], 1)
        self.assertNotIn("percent", s5)  # no stage-completion percentage is computed
        s1 = next(s for s in stages if s["id"] == "1")
        self.assertEqual(s1["counts"]["total"], 0)  # zero-task stage: no 0%/100% verdict exists
        self.assertEqual(unmapped, [])

    def test_duplicate_ids_never_resolve_silently(self):
        tasks = {"T-1": fake_task("T-1", "7", "done"), "T-2": fake_task("T-2", "5", "ready")}
        stages, unmapped = self.join(tasks)
        dups = [s for s in stages if s["id"] == "7"]
        self.assertEqual(len(dups), 2)
        self.assertTrue(all(s["duplicate"] for s in dups))
        self.assertEqual(dups[0]["taskIds"], [])  # ambiguous stage id: tasks are not attached
        self.assertEqual(unmapped, ["T-1"])
        self.assertTrue(any("duplicate stage id '7'" in p for p in self.problems))

    def test_unmapped_and_missing_stage_tasks_stay_visible(self):
        tasks = {"T-1": fake_task("T-1", "9", "ready"), "T-2": fake_task("T-2", "—", "ready"),
                 "T-3": fake_task("T-3", "6", "done")}
        stages, unmapped = self.join(tasks)
        self.assertEqual(sorted(unmapped), ["T-1", "T-2"])
        s6 = next(s for s in stages if s["id"] == "6")
        self.assertEqual(s6["taskIds"], ["T-3"])  # bad stage data never hides readable tasks

    def test_declared_ledger_mismatch_is_a_warning_not_a_rewrite(self):
        tasks = {"T-1": fake_task("T-1", "5", "in progress")}
        stages, _ = self.join(tasks)
        s5 = next(s for s in stages if s["id"] == "5")
        self.assertEqual(s5["declared"], "Planned")  # declared status is not rewritten
        self.assertEqual(s5["counts"]["active"], 1)  # execution counts stay independent

    def test_authored_criteria_evidence_and_coverage(self):
        stages, unmapped = self.join({})
        s5 = next(s for s in stages if s["id"] == "5")
        self.assertEqual([c["id"] for c in s5["criteria"]], ["S5-E1", "S5-E2", "S5-E3"])
        e1, e2, e3 = (c["evidence"] for c in s5["criteria"])
        self.assertEqual(e1["state"], "pass")
        self.assertEqual(e1["refKind"], "file")
        self.assertTrue(e1["refExists"])  # README.md exists in the fixture root
        self.assertEqual(e2["state"], "fail")
        self.assertTrue(e2["external"])  # external URL: a reference, never fetched
        self.assertEqual(e2["refKind"], "url")
        self.assertEqual(e3["state"], "unknown")  # declared criterion without evidence
        self.assertEqual(s5["coverage"], {"kind": "authored", "total": 3,
                                        "states": {"pass": 1, "fail": 1, "unknown": 1}})
        s1 = next(s for s in stages if s["id"] == "1")
        self.assertIsNone(s1["criteria"])
        self.assertEqual(s1["coverage"]["kind"], "unstructured")

    def test_recurring_cycle_and_historical_refs(self):
        stages, _ = self.join({})
        s5 = next(s for s in stages if s["id"] == "5")
        self.assertEqual(s5["recurring"]["kind"], "periodic audit")
        self.assertIn("never closes", s5["recurring"]["note"])
        self.assertEqual(len(s5["recurring"]["cycles"]), 1)
        cyc = s5["recurring"]["cycles"][0]
        self.assertEqual(cyc["id"], "cycle-2026-10-01")
        self.assertEqual(cyc["result"], "completed")
        self.assertEqual(cyc["refKind"], "file")
        self.assertEqual(s5["historicalRefs"], [{"label": "old audit file", "note": "outside this repo"}])

    def test_bad_refs_rejected_and_missing_marked(self):
        plan = """## Roadmap

### Stage 1. R

Status: current.

Exit criteria:
- E-1: escape
  evidence: state=pass; ref=../outside/secret.txt
- E-2: js scheme
  evidence: state=pass; ref=javascript:alert(1)
- E-3: missing file
  evidence: state=pass; ref=no/such/file.md
"""
        stages, problems = dashboard.parse_plan(plan)
        with patch.object(dashboard, "ROOT", self.base), patch.object(dashboard, "OUT", self.base / "out"):
            dashboard.join_stages(stages, problems, {})
        ev = [c["evidence"] for c in stages[0]["criteria"]]
        self.assertEqual(ev[0]["refKind"], "invalid")   # traversal rejected
        self.assertEqual(ev[1]["refKind"], "invalid")   # javascript: rejected
        self.assertEqual(ev[2]["refKind"], "file")
        self.assertFalse(ev[2]["refExists"])            # missing: shown as text, not a link
        self.assertTrue(any("escapes the project root" in p for p in problems))
        self.assertTrue(any("not allowed" in p for p in problems))
        self.assertTrue(any("not found under the project root" in p for p in problems))

    def test_unknown_declared_status_warns_and_stays_raw(self):
        plan = "### Stage 1. X\n\nStatus: under review by committee.\n"
        stages, problems = dashboard.parse_plan(plan)
        dashboard.join_stages(stages, problems, {})
        self.assertIsNone(stages[0]["declared"])
        self.assertEqual(stages[0]["declaredRaw"], "under review by committee.")
        self.assertTrue(any("not a known stage state" in p for p in problems))

    def test_missing_and_malformed_plan_never_hides_tasks(self):
        tasks = {"T-1": fake_task("T-1", "1", "ready")}
        stages, unmapped = dashboard.join_stages([], [], tasks)  # no parsed stages at all
        self.assertEqual(stages, [])
        self.assertEqual(unmapped, ["T-1"])  # task data survives a bad/missing plan


class RuntimeAllowlistTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        self.rt = self.base / ".runtime"
        self.rt.mkdir()

    def tearDown(self):
        self.temp.cleanup()

    def attach(self, tasks):
        problems = []
        with patch.object(dashboard, "RUNTIME", self.rt):
            missing = dashboard.attach_runtime(tasks, problems)
        return missing, problems

    def test_attempt_allowlist_drops_process_internals(self):
        (self.rt / "T-1.json").write_text(json.dumps({"taskId": "T-1", "attempts": [{
            "n": 1, "tool": "devin", "status": "exited", "exitCode": 0,
            "startedAt": "2026-10-20T00:00:00Z", "finishedAt": "2026-10-20T00:10:00Z",
            "requestedModel": "swe-2-high", "effectiveModel": "unknown",
            "limitHit": False, "stopReason": "completed", "workerTimeout": 1200,
            "pid": 1234, "machineLease": "abc", "workdir": "C:/secret/dir",
            "log": str(self.base / "x" / "T-1.1.log"),
            "launch": {"argv": ["-p", "prompt text"]}, "resourceCheck": {"argv": ["a"]},
            "quotaGroup": "devin"}]}), encoding="utf-8")
        tasks = {"T-1": fake_task("T-1", "1")}
        self.attach(tasks)
        att = tasks["T-1"]["attempts"][0]
        self.assertEqual(att["requestedModel"], "swe-2-high")
        self.assertEqual(att["effectiveModel"], "unknown")
        for banned in ("pid", "machineLease", "workdir", "launch", "resourceCheck",
                       "quotaGroup", "argv", "env", "baseline"):
            self.assertNotIn(banned, att)
        self.assertEqual(att["logRef"], "T-1.1.log")  # outside root -> basename only

    def test_a_reconciled_dead_attempt_exports_a_final_state(self):
        """T-274: the dashboard layer exports the same record every observer reconciled -
        a dead worker's attempt is 'error'/'dead', never 'running' (the launcher owns the
        record; the export is read-only and mirrors it)."""
        p = subprocess.Popen([sys.executable, "-c", "pass"])
        start = run_task.pid_start(p.pid)
        p.wait()  # worker vanished without a final state
        (self.rt / "T-1.json").write_text(json.dumps({"taskId": "T-1", "attempts": [{
            "n": 1, "tool": "devin", "status": "running", "pid": p.pid,
            "pidStart": start, "startedAt": "2026-10-20T00:00:00Z"}]}), encoding="utf-8")
        with patch.object(run_task, "RT_DIR", self.rt):
            self.assertTrue(run_task.reconcile_dead_attempt("T-1"))
        tasks = {"T-1": fake_task("T-1", "1")}
        self.attach(tasks)
        att = tasks["T-1"]["attempts"][0]
        self.assertEqual(att["status"], "error")
        self.assertEqual(att["stopReason"], "dead")

    def test_routing_allowlist_and_degradation(self):
        (self.rt / "T-1.route.json").write_text(json.dumps([
            {"event": "assessment", "task": "T-1", "at": "t", "source": "jev", "status": "ok",
             "tool": "devin", "model": "swe-2-high", "recommended": ["devin-swe-2"],
             "selected": {"option": "devin-swe-2", "model": "swe-2-high", "secret": "x"},
             "availability": {"at": "t0", "source": "probe", "rawReport": "x"},
             "usage": {"input_tokens": 5}, "jev": {"model": "x", "usage": {}},
             "probabilities": {"a": 1}, "requestId": "req_1"},
            {"event": "admission", "task": "T-1", "at": "t2",
             "admitted": {"tool": "devin", "model": "swe-2-high", "tier": "high",
                          "option": "devin-swe-2", "secretField": "x"},
             "deviation": False},
            {"event": "mystery", "payload": "not exported"}]), encoding="utf-8")
        tasks = {"T-1": fake_task("T-1", "1"), "T-2": fake_task("T-2", "1")}
        self.attach(tasks)
        r = tasks["T-1"]["routing"]
        self.assertEqual(len(r["assessments"]), 1)
        self.assertNotIn("usage", r["assessments"][0])
        self.assertNotIn("probabilities", r["assessments"][0])
        self.assertNotIn("requestId", r["assessments"][0])
        self.assertEqual(r["assessments"][0]["selected"],
                         {"option": "devin-swe-2", "model": "swe-2-high"})
        self.assertEqual(r["assessments"][0]["availability"], {"at": "t0", "source": "probe"})
        self.assertEqual(len(r["events"]), 1)  # mystery event is not exported
        self.assertEqual(r["events"][0]["admitted"]["model"], "swe-2-high")
        self.assertNotIn("secretField", r["events"][0]["admitted"])
        self.assertIsNone(tasks["T-2"]["routing"])  # absent record -> unknown, not invented

    def test_verify_records_allowlist_and_stale_binding(self):
        (self.rt / "T-1.verify.json").write_text(json.dumps([
            {"n": 1, "at": "t", "ok": True, "sha": "oldsha1", "criteria": {"V-1": "pass"},
             "problems": [], "checks": [{"cmd": "c", "exit": 0, "out": "lots of output"}],
             "log": "x.log"}]), encoding="utf-8")
        t1 = fake_task("T-1", "1")
        t1["commit"] = "newsha9"  # record bound to a different artifact
        tasks = {"T-1": t1}
        self.attach(tasks)
        v = tasks["T-1"]["verifications"][0]
        self.assertEqual(v["criteria"], {"V-1": "pass"})
        self.assertTrue(v["stale"])  # artifact-mismatched evidence is labeled stale
        self.assertEqual(v["checks"], [{"cmd": "c", "exit": 0}])  # check output text is not exported

    def test_malformed_and_absent_runtime_records(self):
        (self.rt / "T-1.json").write_text("{ not json", encoding="utf-8")
        tasks = {"T-1": fake_task("T-1", "1"), "T-2": fake_task("T-2", "1")}
        missing, problems = self.attach(tasks)
        self.assertFalse(missing)
        self.assertIsNone(tasks["T-1"]["attempts"])
        self.assertIsNone(tasks["T-2"]["attempts"])
        self.assertTrue(any("T-1.json" in p for p in problems))
        with patch.object(dashboard, "RUNTIME", self.base / "nope"):
            problems2 = []
            self.assertTrue(dashboard.attach_runtime(tasks, problems2))
            self.assertIsNone(tasks["T-1"]["attempts"])  # absent dir: not recorded, not a crash


class RoadmapPayloadTests(unittest.TestCase):
    def test_demo_roadmap_fixture_covers_plan_cases(self):
        g, _, _ = dashboard.demo_graph()
        self.assertEqual(g["schemaVersion"], 1)
        self.assertTrue(g["provenance"]["synthetic"])
        by_id = {}
        for s in g["stages"]:
            by_id.setdefault(s["id"], []).append(s)
        self.assertEqual(len(by_id), 6)  # six unique stages; the duplicate adds a 7th record
        self.assertEqual(len(g["stages"]), 7)
        self.assertTrue(all(s["duplicate"] for s in by_id["3"]))
        zero = [s["id"] for s in g["stages"] if s["counts"]["total"] == 0]
        self.assertTrue({"1", "2", "3", "4"} <= set(zero))  # zero-task stages stay visible
        s4 = by_id["4"][0]
        self.assertEqual(len(s4["recurring"]["cycles"]), 1)  # recurring stage, one cycle
        s6 = by_id["6"][0]
        states = s6["coverage"]["states"]
        self.assertEqual(states.get("fail"), 1)      # failed external evidence
        self.assertEqual(states.get("pending"), 1)   # pending external evidence
        self.assertGreater(s6["counts"]["accepted"], 0)  # accepted tasks alongside
        s5 = by_id["5"][0]
        self.assertEqual(s5["declared"], "Planned")  # active planned stage
        self.assertGreater(s5["counts"]["active"], 0)
        self.assertIn("T-108", g["diagnostics"]["unmappedTaskIds"])
        self.assertTrue(any("duplicate stage id" in w for w in g["diagnostics"]["warnings"]))
        t103 = next(t for t in g["tasks"] if t["id"] == "T-103")
        self.assertEqual(len(t103["attempts"]), 2)   # recorded attempt history
        self.assertIsNotNone(t103["routing"])

    def test_demo_determinism_includes_roadmap(self):
        g1, _, _ = dashboard.demo_graph()
        g2, _, _ = dashboard.demo_graph()
        self.assertEqual(json.dumps(g1, sort_keys=True), json.dumps(g2, sort_keys=True))

    def test_negative_verdict_and_stale_link_stay_distinct(self):
        g, _, _ = dashboard.demo_graph()
        t103 = next(t for t in g["tasks"] if t["id"] == "T-103")
        self.assertTrue(t103["checkedBy"][0]["stale"])  # stale Verifies SHA labeled stale
        warnings = g["diagnostics"]["warnings"]
        self.assertTrue(any("stale link" in w for w in warnings))


class RoadmapPageTests(unittest.TestCase):
    """T-046: the roadmap page consumes the shared payload; existing pages stay wired."""

    def page(self, demo=True):
        out = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(out, ignore_errors=True))
        with patch.object(dashboard, "OUT", out), contextlib.redirect_stdout(io.StringIO()):
            dashboard.main(["--demo"] if demo else [])
        return (out / "roadmap.html").read_text(encoding="utf-8")

    def test_roadmap_page_is_self_contained(self):
        page = self.page()
        for marker in ("/*COMMON_CSS*/", "/*COMMON_JS*/", "/*FILTERBAR_CSS*/",
                       "/*FILTERBAR_JS*/", "/*ROADMAP_CSS*/", "/*ROADMAP_JS*/", "__DATA__"):
            self.assertNotIn(marker, page)
        self.assertIn("const DATA = {", page)  # payload embedded, no external fetch
        self.assertNotIn("http://", page.split("const DATA =")[0].split("</script>")[0])

    def test_all_pages_carry_roadmap_navigation(self):
        for tpl in ("template.html", "graph_template.html", "roadmap_template.html"):
            page = dashboard.render(tpl)
            self.assertIn('href="roadmap.html"', page, tpl)
            self.assertIn('href="index.html"', page, tpl)
            self.assertIn('href="graph.html"', page, tpl)

    def test_roadmap_vocabulary_keeps_the_three_facts_separate(self):
        js = (dashboard.HERE / "roadmap.js").read_text(encoding="utf-8")
        for label in ("Declared status", "Local tasks", "Exit-criteria evidence",
                      "No local tasks", "not tracked per criterion", "Unmapped",
                      "Active blockers", "Recurring:", "stale", "not recorded", "unknown"):
            self.assertIn(label, js)
        tpl = (dashboard.HERE / "roadmap_template.html").read_text(encoding="utf-8")
        self.assertIn("stage list unaffected", tpl)      # filters slice tasks only
        self.assertIn("C.taskCard", tpl)                 # drill-down reuses the shared card
        self.assertIn('C.initHeader("roadmap"', tpl)     # shared header/theme/built chrome
        for view in ("cards", "journey", "matrix"):      # all three approved layouts
            self.assertIn(f'data-v="{view}"', tpl)

    def test_roadmap_page_marks_demo_and_shows_diagnostics(self):
        page = self.page()
        self.assertIn("DEMO DATA", page)
        self.assertIn("Diagnostics — build snapshot", page)
        self.assertIn("Payload provenance", page)
        self.assertIn("unmappedTaskIds", page)           # the payload field travels to the page

    def test_roadmap_runtime_sections_allowlist_only(self):
        js = (dashboard.HERE / "roadmap.js").read_text(encoding="utf-8")
        for banned in ("argv", "env", "pid", "quota", "machineLease", "workdir"):
            self.assertNotIn(banned, js)


GOLDEN_DEMO = json.loads(r"""{"commits": [["2026-10-10T12:00:00+03:00", "demo ledger update 0"], ["2026-10-11T12:00:00+03:00", "demo ledger update 1"], ["2026-10-12T12:00:00+03:00", "demo ledger update 2"], ["2026-10-13T12:00:00+03:00", "demo ledger update 3"], ["2026-10-14T12:00:00+03:00", "demo ledger update 4"], ["2026-10-15T12:00:00+03:00", "demo ledger update 5"], ["2026-10-16T12:00:00+03:00", "demo ledger update 6"], ["2026-10-17T12:00:00+03:00", "demo ledger update 7"], ["2026-10-18T12:00:00+03:00", "demo ledger update 8"]], "edges": [{"from": "T-105", "kind": "dep", "t0": "2026-10-15T12:00:00+03:00", "t1": null, "to": "T-106"}, {"from": "T-103", "kind": "dep", "t0": "2026-10-14T12:00:00+03:00", "t1": null, "to": "T-107"}, {"from": "T-105", "kind": "succ", "to": "T-106"}, {"from": "T-102", "kind": "check", "sha": "abc1234", "stale": false, "to": "T-101"}, {"from": "T-104", "kind": "check", "sha": "deadbeef", "stale": true, "to": "T-103"}], "metrics": {"cost": null, "definitions": {"attempts": "Launcher attempts recorded in .agentsflower/tasks/.runtime/T-NNN.json.", "cost": "Token, context and cost telemetry is not recorded by AgentFlow tools; reported as N/A.", "firstPassGateRate": "First recorded `gate.py verify` result per task (.agentsflower/tasks/.runtime/T-NNN.verify.json record #1, field `ok`). A later PASS never rewrites the first attempt. Denominator: only tasks with at least one verify record; tasks without records are counted in tasksWithoutEvidence, never as failures.", "leadSeconds": "Last attempt finishedAt minus first attempt startedAt. null (N/A) when attempt history or timestamps are missing; zero is never substituted for missing evidence.", "routingOutcomes": "Jev route recommendations (T-NNN.route.json) vs the tool of the last recorded attempt and the final ledger Status. Descriptive only; no causal model-quality or efficiency claim.", "testerVerdicts": "Verdict line of tester Task Files. pass / partial / unverified / fail are all valid reports: a fail verdict is a completed negative review, not a worker failure."}, "firstPassGateRate": [{"firstVerifyPass": 1, "role": "developer", "tasks": 2, "tool": "codex"}, {"firstVerifyPass": 1, "role": "tester", "tasks": 1, "tool": "devin"}], "leadSeconds": [{"max": 7200.0, "median": 5400.0, "min": 3600.0, "role": "developer", "tasks": 2, "tool": "codex"}], "note": "DEMO fixture; not real project evidence.", "tasksWithoutEvidence": 5, "testerVerdicts": {"none-recorded": 1, "pass": 1}}, "pings": ["2026-10-10T12:00:00+03:00", "2026-10-10T19:12:00+03:00", "2026-10-11T02:24:00+03:00", "2026-10-11T09:36:00+03:00", "2026-10-11T16:48:00+03:00", "2026-10-12T00:00:00+03:00", "2026-10-12T07:12:00+03:00", "2026-10-12T14:24:00+03:00", "2026-10-12T21:36:00+03:00", "2026-10-13T04:48:00+03:00", "2026-10-13T12:00:00+03:00", "2026-10-13T19:12:00+03:00", "2026-10-14T02:24:00+03:00", "2026-10-14T09:36:00+03:00", "2026-10-14T16:48:00+03:00", "2026-10-15T00:00:00+03:00", "2026-10-15T07:12:00+03:00", "2026-10-15T14:24:00+03:00", "2026-10-15T21:36:00+03:00", "2026-10-16T04:48:00+03:00", "2026-10-16T12:00:00+03:00", "2026-10-16T19:12:00+03:00", "2026-10-17T02:24:00+03:00", "2026-10-17T09:36:00+03:00"], "tasks": [{"attemptsHint": 0, "blockedBy": [], "blocks": [], "body": "Outcome: done\nVerdict: completed", "c0": 1791622800.0, "chain": "T-101", "check": "Tester assigned", "checkedBy": [{"id": "T-102", "sha": "abc1234", "stale": false, "status": "Done", "verdict": "completed"}], "commit": "abc1234", "created": "2026-10-10", "createdAt": "2026-10-10T12:00:00+03:00", "deps": [], "endAt": "2026-10-12T12:00:00+03:00", "file": ".agentflow/tasks/T-101-demo.md", "fileHref": "#", "final": true, "goal": "Demo goal text.", "goalFull": "Demo goal text.", "id": "T-101", "ind": "none", "notes": "DEMO DATA row", "origin": "Orchestrator", "originWhy": "default: the Task File is written by the Orchestrator", "outcomeRaw": "done", "outcomeSrc": "Outcome", "reportCommit": {"label": "Change:", "line": "Change: abc1234", "sha": "abc1234"}, "result": "Completed by worker", "resultFull": "Outcome: done\nVerdict: completed", "resultText": "Outcome: done\nVerdict: completed", "role": "Developer", "roleKey": "developer", "size": {"add": 80, "codeAdd": 60, "codeDel": 15, "codeFiles": 3, "commits": 2, "del": 20, "files": 5}, "sizeCls": "S", "sizeN": 75, "stage": "1", "status": "Done", "statusKey": "done", "timeline": [["2026-10-10T12:00:00+03:00", "Ready"], ["2026-10-11T00:00:00+03:00", "In progress"], ["2026-10-12T12:00:00+03:00", "Done"]], "title": "Launcher parity fix", "tool": "Codex", "toolRaw": "codex", "updated": "2026-10-12", "verdict": "completed", "verifies": null, "waitsOwner": false, "work": ["2026-10-10T21:36:00+03:00", "2026-10-11T09:36:00+03:00"]}, {"attemptsHint": 0, "blockedBy": [], "blocks": [], "body": "Outcome: done\nVerdict: completed", "c0": 1791709200.0, "chain": "T-102", "check": "—", "checkedBy": [], "commit": "def5678", "created": "2026-10-11", "createdAt": "2026-10-11T12:00:00+03:00", "deps": [], "endAt": "2026-10-13T12:00:00+03:00", "file": ".agentflow/tasks/T-102-demo.md", "fileHref": "#", "final": true, "goal": "Demo goal text.", "goalFull": "Demo goal text.", "id": "T-102", "ind": "tester", "notes": "DEMO DATA row", "origin": "Orchestrator", "originWhy": "default: the Task File is written by the Orchestrator", "outcomeRaw": "done", "outcomeSrc": "Outcome", "reportCommit": {"label": "Change:", "line": "Change: def5678", "sha": "def5678"}, "result": "Completed by worker", "resultFull": "Outcome: done\nVerdict: completed", "resultText": "Outcome: done\nVerdict: completed", "role": "Tester", "roleKey": "tester", "size": {"add": 80, "codeAdd": 60, "codeDel": 15, "codeFiles": 3, "commits": 2, "del": 20, "files": 5}, "sizeCls": "S", "sizeN": 75, "stage": "1", "status": "Done", "statusKey": "done", "timeline": [["2026-10-11T12:00:00+03:00", "Ready"], ["2026-10-12T00:00:00+03:00", "In progress"], ["2026-10-13T12:00:00+03:00", "Done"]], "title": "Verify launcher parity", "tool": "devin", "toolRaw": "devin", "updated": "2026-10-13", "verdict": "completed", "verifies": {"sha": "abc1234", "stale": false, "task": "T-101"}, "waitsOwner": false, "work": []}, {"attemptsHint": 0, "blockedBy": [], "blocks": ["T-107"], "body": "Outcome: done\nVerdict: completed", "c0": 1791795600.0, "chain": "T-103", "check": "Tester assigned (stale link)", "checkedBy": [{"id": "T-104", "sha": "deadbeef", "stale": true, "status": "In progress", "verdict": ""}], "commit": "9f00dc1", "created": "2026-10-12", "createdAt": "2026-10-12T12:00:00+03:00", "deps": [], "endAt": null, "file": ".agentflow/tasks/T-103-demo.md", "fileHref": "#", "final": false, "goal": "Demo goal text.", "goalFull": "Demo goal text.", "id": "T-103", "ind": "tester", "notes": "DEMO DATA row", "origin": "Orchestrator", "originWhy": "default: the Task File is written by the Orchestrator", "outcomeRaw": "done", "outcomeSrc": "Outcome", "reportCommit": {"label": "Change:", "line": "Change: 9f00dc1", "sha": "9f00dc1"}, "result": "Completed by worker", "resultFull": "Outcome: done\nVerdict: completed", "resultText": "Outcome: done\nVerdict: completed", "role": "Developer", "roleKey": "developer", "size": {"add": 80, "codeAdd": 60, "codeDel": 15, "codeFiles": 3, "commits": 2, "del": 20, "files": 5}, "sizeCls": "S", "sizeN": 75, "stage": "2", "status": "In review", "statusKey": "review", "timeline": [["2026-10-12T12:00:00+03:00", "Ready"], ["2026-10-13T00:00:00+03:00", "In progress"], ["2026-10-14T12:00:00+03:00", "In review"]], "title": "Honest metrics dashboard", "tool": "devin", "toolRaw": "devin", "updated": "2026-10-14", "verdict": "completed", "verifies": null, "waitsOwner": false, "work": ["2026-10-12T21:36:00+03:00", "2026-10-13T09:36:00+03:00"]}, {"attemptsHint": 0, "blockedBy": [], "blocks": [], "body": "Outcome: in progress\nVerdict: ", "c0": 1791882000.0, "chain": "T-104", "check": "—", "checkedBy": [], "commit": "", "created": "2026-10-13", "createdAt": "2026-10-13T12:00:00+03:00", "deps": [], "endAt": null, "file": ".agentflow/tasks/T-104-demo.md", "fileHref": "#", "final": false, "goal": "Demo goal text.", "goalFull": "Demo goal text.", "id": "T-104", "ind": "tester", "notes": "DEMO DATA row", "origin": "Orchestrator", "originWhy": "default: the Task File is written by the Orchestrator", "outcomeRaw": "in progress", "outcomeSrc": "Outcome", "reportCommit": null, "result": "No report", "resultFull": "Outcome: in progress\nVerdict: ", "resultText": "Outcome: in progress\nVerdict: ", "role": "Tester", "roleKey": "tester", "size": {"add": 80, "codeAdd": 60, "codeDel": 15, "codeFiles": 3, "commits": 2, "del": 20, "files": 5}, "sizeCls": "S", "sizeN": 75, "stage": "2", "status": "In progress", "statusKey": "in progress", "timeline": [["2026-10-13T12:00:00+03:00", "Ready"], ["2026-10-13T12:00:00+03:00", "In progress"]], "title": "Verify metrics dashboard", "tool": "Codex", "toolRaw": "codex", "updated": "2026-10-15", "verdict": "", "verifies": {"sha": "deadbeef", "stale": true, "task": "T-103"}, "waitsOwner": false, "work": []}, {"attemptsHint": 0, "blockedBy": [], "blocks": ["T-106"], "body": "Outcome: blocked\nVerdict: ", "c0": 1791968400.0, "chain": "T-106", "check": "No independent check", "checkedBy": [], "commit": "", "created": "2026-10-14", "createdAt": "2026-10-14T12:00:00+03:00", "deps": [], "endAt": "2026-10-16T12:00:00+03:00", "file": ".agentflow/tasks/T-105-demo.md", "fileHref": "#", "final": true, "goal": "Demo goal text.", "goalFull": "Demo goal text.", "id": "T-105", "ind": "none", "notes": "DEMO DATA row", "origin": "Orchestrator", "originWhy": "default: the Task File is written by the Orchestrator", "outcomeRaw": "blocked", "outcomeSrc": "Outcome", "reportCommit": null, "result": "Worker blocked", "resultFull": "Outcome: blocked\nVerdict: ", "resultText": "Outcome: blocked\nVerdict: ", "role": "Developer", "roleKey": "developer", "size": {"add": 80, "codeAdd": 60, "codeDel": 15, "codeFiles": 3, "commits": 2, "del": 20, "files": 5}, "sizeCls": "S", "sizeN": 75, "stage": "2", "status": "Rejected", "statusKey": "rejected", "timeline": [["2026-10-14T12:00:00+03:00", "Ready"], ["2026-10-15T00:00:00+03:00", "In progress"], ["2026-10-16T12:00:00+03:00", "Rejected"]], "title": "Old probe cleanup", "tool": "Antigravity", "toolRaw": "agy", "updated": "2026-10-16", "verdict": "", "verifies": null, "waitsOwner": false, "work": ["2026-10-14T21:36:00+03:00", "2026-10-15T09:36:00+03:00"]}, {"attemptsHint": 0, "blockedBy": [], "blocks": [], "body": "Outcome: in progress\nVerdict: ", "c0": 1792054800.0, "chain": "T-106", "check": "No independent check", "checkedBy": [], "commit": "", "created": "2026-10-15", "createdAt": "2026-10-15T12:00:00+03:00", "deps": ["T-105"], "endAt": null, "file": ".agentflow/tasks/T-106-demo.md", "fileHref": "#", "final": false, "goal": "Demo goal text.", "goalFull": "Demo goal text.", "id": "T-106", "ind": "none", "notes": "DEMO DATA row", "origin": "Orchestrator", "originWhy": "default: the Task File is written by the Orchestrator", "outcomeRaw": "in progress", "outcomeSrc": "Outcome", "reportCommit": null, "result": "No report", "resultFull": "Outcome: in progress\nVerdict: ", "resultText": "Outcome: in progress\nVerdict: ", "role": "Developer", "roleKey": "developer", "size": {"add": 80, "codeAdd": 60, "codeDel": 15, "codeFiles": 3, "commits": 2, "del": 20, "files": 5}, "sizeCls": "S", "sizeN": 75, "stage": "2", "status": "In progress", "statusKey": "in progress", "timeline": [["2026-10-15T12:00:00+03:00", "Ready"], ["2026-10-15T12:00:00+03:00", "In progress"]], "title": "Successor probe cleanup", "tool": "Codex", "toolRaw": "codex", "updated": "2026-10-17", "verdict": "", "verifies": null, "waitsOwner": false, "work": ["2026-10-15T21:36:00+03:00", "2026-10-16T09:36:00+03:00"]}, {"attemptsHint": 0, "blockedBy": ["T-103"], "blocks": [], "body": "", "c0": 1792141200.0, "chain": "T-107", "check": "—", "checkedBy": [], "commit": "", "created": "2026-10-16", "createdAt": "2026-10-16T12:00:00+03:00", "deps": ["T-103"], "endAt": null, "file": ".agentflow/tasks/T-107-demo.md", "fileHref": "#", "final": false, "goal": "Demo goal text.", "goalFull": "Demo goal text.", "id": "T-107", "ind": "none", "notes": "DEMO DATA row", "origin": "Orchestrator", "originWhy": "default: the Task File is written by the Orchestrator", "outcomeRaw": "", "outcomeSrc": "", "reportCommit": null, "result": "No report", "resultFull": "", "resultText": "", "role": "Deployer", "roleKey": "deployer", "size": {"add": 80, "codeAdd": 60, "codeDel": 15, "codeFiles": 3, "commits": 2, "del": 20, "files": 5}, "sizeCls": "S", "sizeN": 75, "stage": "2", "status": "Blocked", "statusKey": "blocked", "timeline": [["2026-10-16T12:00:00+03:00", "Ready"], ["2026-10-17T00:00:00+03:00", "In progress"]], "title": "Deploy staging update", "tool": "Claude Code", "toolRaw": "claude", "updated": "2026-10-18", "verdict": "", "verifies": null, "waitsOwner": false, "work": []}, {"attemptsHint": 0, "blockedBy": [], "blocks": [], "body": "", "c0": 1792227600.0, "chain": "T-108", "check": "No independent check", "checkedBy": [], "commit": "", "created": "2026-10-17", "createdAt": "2026-10-17T12:00:00+03:00", "deps": [], "endAt": "2026-10-19T12:00:00+03:00", "file": ".agentflow/tasks/T-108-demo.md", "fileHref": "#", "final": true, "goal": "Demo goal text.", "goalFull": "Demo goal text.", "id": "T-108", "ind": "none", "notes": "DEMO DATA row", "origin": "Orchestrator", "originWhy": "default: the Task File is written by the Orchestrator", "outcomeRaw": "", "outcomeSrc": "", "reportCommit": null, "result": "No report", "resultFull": "", "resultText": "", "role": "Developer", "roleKey": "developer", "size": {"add": 80, "codeAdd": 60, "codeDel": 15, "codeFiles": 3, "commits": 2, "del": 20, "files": 5}, "sizeCls": "S", "sizeN": 75, "stage": "1", "status": "Cancelled", "statusKey": "cancelled", "timeline": [["2026-10-17T12:00:00+03:00", "Ready"], ["2026-10-18T00:00:00+03:00", "In progress"], ["2026-10-19T12:00:00+03:00", "Cancelled"]], "title": "Cancelled experiment", "tool": "Codex", "toolRaw": "codex", "updated": "2026-10-19", "verdict": "", "verifies": null, "waitsOwner": false, "work": ["2026-10-17T21:36:00+03:00", "2026-10-18T09:36:00+03:00"]}]}""")  # demo payload produced by the pre-roadmap build on the same fixture


GOLDEN_TASKS = json.loads(r"""[{"attemptsHint": 0, "blockedBy": [], "blocks": [], "body": "# T-001: Change something\nRole: developer\nTool: codex\nIndependent check: tester\n## Goal\nDemo goal.\n## Result\nOutcome: completed\nChange: 9f00dc1\n", "c0": 0, "chain": "T-001", "check": "Tester required, no report", "checkedBy": [], "commit": "9f00dc1", "created": "2026-10-16", "deps": [], "file": "T-001-dev.md", "fileHref": "../T-001-dev.md", "final": true, "goal": "Demo goal.", "goalFull": "Demo goal.", "id": "T-001", "ind": "tester", "notes": "", "origin": "Orchestrator", "originWhy": "default: the Task File is written by the Orchestrator", "outcomeRaw": "completed", "outcomeSrc": "Outcome", "reportCommit": {"label": "Change:", "line": "9f00dc1", "sha": "9f00dc1"}, "result": "Completed by worker", "resultFull": "Outcome: completed\nChange: 9f00dc1", "resultText": "Outcome: completed Change: 9f00dc1", "role": "Developer", "roleKey": "developer", "stage": "1", "status": "Done", "statusKey": "done", "title": "Change something", "tool": "not set", "toolRaw": "", "updated": "2026-10-16", "verdict": "", "verifies": null, "waitsOwner": false}, {"attemptsHint": 0, "blockedBy": [], "blocks": [], "body": "# T-002: Verify the delivery of T-001 by hand\nRole: tester\nTool: devin\nVerifies: T-003 @ deadbee\n## Goal\nDemo goal.\n## Result\nOutcome: completed\nVerdict: fail\n", "c0": 0, "chain": "T-002", "check": "—", "checkedBy": [], "commit": "", "created": "2026-10-16", "deps": [], "file": "T-002-check.md", "fileHref": "../T-002-check.md", "final": true, "goal": "Demo goal.", "goalFull": "Demo goal.", "id": "T-002", "ind": "", "notes": "", "origin": "Orchestrator", "originWhy": "default: the Task File is written by the Orchestrator", "outcomeRaw": "completed", "outcomeSrc": "Outcome", "reportCommit": null, "result": "Completed by worker", "resultFull": "Outcome: completed\nVerdict: fail", "resultText": "Outcome: completed Verdict: fail", "role": "Tester", "roleKey": "tester", "stage": "1", "status": "Done", "statusKey": "done", "title": "Verify the delivery of T-001 by hand", "tool": "not set", "toolRaw": "", "updated": "2026-10-16", "verdict": "fail", "verifies": {"sha": "deadbee", "stale": true, "task": "T-003"}, "waitsOwner": false}, {"attemptsHint": 0, "blockedBy": [], "blocks": [], "body": "# T-003: Another change\nRole: developer\nTool: codex\nIndependent check: none - local\n## Goal\nDemo goal.\n## Result\nOutcome: completed\nChange: abc1234\n", "c0": 0, "chain": "T-003", "check": "Tester: fail (stale link)", "checkedBy": [{"id": "T-002", "sha": "deadbee", "stale": true, "status": "Done", "verdict": "fail"}], "commit": "abc1234", "created": "2026-10-16", "deps": [], "file": "T-003-other.md", "fileHref": "../T-003-other.md", "final": true, "goal": "Demo goal.", "goalFull": "Demo goal.", "id": "T-003", "ind": "none", "notes": "", "origin": "Orchestrator", "originWhy": "default: the Task File is written by the Orchestrator", "outcomeRaw": "completed", "outcomeSrc": "Outcome", "reportCommit": {"label": "Change:", "line": "abc1234", "sha": "abc1234"}, "result": "Completed by worker", "resultFull": "Outcome: completed\nChange: abc1234", "resultText": "Outcome: completed Change: abc1234", "role": "Developer", "roleKey": "developer", "stage": "1", "status": "Done", "statusKey": "done", "title": "Another change", "tool": "not set", "toolRaw": "", "updated": "2026-10-16", "verdict": "", "verifies": null, "waitsOwner": false}]""")  # task payload of the pre-roadmap build on the fixed 3-task fixture above


OFFSET_ISO = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|[+-]\d\d:\d\d)$")


def _instant(value):
    """Offset-aware ISO strings -> epoch seconds; everything else verbatim.

    demo_graph() renders fixture instants in the machine's local offset
    (`fromtimestamp().astimezone()`), so the same instant serializes
    differently across TZ/DST states; compare instants, not strings."""
    if isinstance(value, str) and OFFSET_ISO.match(value):
        return dashboard._iso_dt(value).timestamp()
    if isinstance(value, list):
        return [_instant(v) for v in value]
    if isinstance(value, dict):
        return {k: _instant(v) for k, v in value.items()}
    return value


def _local_date(dt):
    """The `YYYY-MM-DD` string `days(n)[:10]` yields for an instant on this machine."""
    return datetime.fromtimestamp(dt.timestamp()).date().isoformat()


class TaskFieldRegressionTests(unittest.TestCase):
    """P-08: existing task fields are unchanged vs the pre-change build on the same inputs."""
    def test_fixed_fixture_task_fields_match_pre_roadmap_build(self):
        """Every field the pre-change build emitted for the DEV/TESTER/OTHER fixture is identical."""
        rows = [row("T-001", "Change something", "developer", commit="9f00dc1"),
                row("T-002", "Verify the delivery of T-001 by hand", "tester"),
                row("T-003", "Another change", "developer", commit="abc1234")]
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name)
        (base / "T-001-dev.md").write_text(DEV, encoding="utf-8")
        (base / "T-002-check.md").write_text(TESTER, encoding="utf-8")
        (base / "T-003-other.md").write_text(OTHER, encoding="utf-8")
        files = {"T-001": base / "T-001-dev.md", "T-002": base / "T-002-check.md",
                 "T-003": base / "T-003-other.md"}
        with patch.object(dashboard, "ROOT", base), patch.object(dashboard, "OUT", base / "out"):
            tasks, goal_text = dashboard.build_tasks(rows, files, {}, {})
            dashboard.link_checks(tasks)
            graph = dashboard.finish_graph(tasks, goal_text, [], [], [], [])
        self.assertEqual([t["id"] for t in graph["tasks"]], [t["id"] for t in GOLDEN_TASKS])
        for old, new in zip(GOLDEN_TASKS, graph["tasks"]):
            for k, v in old.items():
                self.assertEqual(new.get(k), v, f"task {old['id']} field {k!r} changed")

    def test_demo_task_fields_match_pre_roadmap_build(self):
        """Demo payload: all pre-existing fields identical; `stage` differs only because the
        fixture input was reassigned across roadmap stages for P-07 coverage."""
        g, _, _ = dashboard.demo_graph()
        self.assertEqual([t["id"] for t in g["tasks"]], [t["id"] for t in GOLDEN_DEMO["tasks"]])
        for old, new in zip(GOLDEN_DEMO["tasks"], g["tasks"]):
            for k, v in old.items():
                if k == "stage":
                    continue  # fixture input changed, not a computed field regression
                if k == "created":     # local-rendered date of the createdAt instant
                    v = _local_date(dashboard._iso_dt(old["createdAt"]))
                elif k == "updated":   # local-rendered date of the endAt (else createdAt+2d) instant
                    ref = dashboard._iso_dt(old["endAt"] or old["createdAt"])
                    v = _local_date(ref if old["endAt"] else ref + timedelta(days=2))
                self.assertEqual(_instant(new.get(k)), _instant(v),
                                 f"task {old['id']} field {k!r} changed")
        for name in ("edges", "commits", "pings", "metrics"):
            self.assertEqual(_instant(g[name]), _instant(GOLDEN_DEMO[name]), name)


LEDGER_V1 = """# Task Ledger

| ID | Title | Stage | Role | Tool | Status | Depends on | Commit / artifact | Notes | Updated |
|---|---|---|---|---|---|---|---|---|---|
| T-001 | Base task | 1 | developer | devin | ready |  |  |  | 2026-10-01 |
| T-002 | Follow-up | 1 | developer | devin | ready | T-001 |  |  | 2026-10-01 |
"""

LEDGER_V2 = """# Task Ledger

| ID | Title | Stage | Role | Tool | Status | Depends on | Commit / artifact | Notes | Updated |
|---|---|---|---|---|---|---|---|---|---|
| T-001 | Base task | 1 | developer | devin | in progress |  |  |  | 2026-10-20 |
| T-002 | Follow-up | 1 | developer | devin | ready | T-001 |  |  | 2026-10-01 |
"""

TASKFILE = """# {tid}: demo
Role: developer
## Goal
Demo goal.
"""


class MigratedHistoryTests(unittest.TestCase):
    """T-186: ledger and Task File history that spans the .agentflow -> .agentsflower
    rename must be replayed by the graph build, not dropped at the migration commit."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.repo = Path(self.temp.name) / "proj"
        (self.repo / ".agentflow" / "state").mkdir(parents=True)
        (self.repo / ".agentflow" / "tasks").mkdir(parents=True)
        (self.repo / ".agentflow" / "state" / "tasks.md").write_text(LEDGER_V1, encoding="utf-8")
        (self.repo / ".agentflow" / "tasks" / "T-001-a.md").write_text(TASKFILE.format(tid="T-001"), encoding="utf-8")
        (self.repo / ".agentflow" / "tasks" / "T-002-b.md").write_text(TASKFILE.format(tid="T-002"), encoding="utf-8")
        self.git("init", "-q")
        self.git("add", "-A")
        self.git("commit", "-qm", "pre-migration ledger")
        self.pre_ts = self.git("log", "-1", "--format=%aI").strip()
        (self.repo / ".agentflow").rename(self.repo / ".agentsflower")  # the 2.16.0 rename
        self.git("add", "-A")
        self.git("commit", "-qm", "migrate to .agentsflower")
        (self.repo / ".agentsflower" / "state" / "tasks.md").write_text(LEDGER_V2, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "post-migration status change")

    def tearDown(self):
        self.temp.cleanup()

    def git(self, *args):
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
        return subprocess.run(["git", "-C", str(self.repo), *args],
                              env=env, capture_output=True, text=True).stdout

    def test_history_replays_both_layouts(self):
        """Dep edges and status timelines recorded under .agentflow/ survive the rename."""
        with patch.object(dashboard, "ROOT", self.repo):
            timeline, edges, commits = dashboard.history()
        dep = [e for e in edges if e["kind"] == "dep"]
        self.assertEqual([(e["from"], e["to"]) for e in dep], [("T-001", "T-002")])
        self.assertEqual(dep[0]["t0"], self.pre_ts)      # edge opened before the rename
        self.assertIsNone(dep[0]["t1"])                  # still open
        self.assertGreaterEqual(len(timeline.get("T-001", [])), 2)  # ready -> in progress
        self.assertTrue(any("pre-migration ledger" in s for _, s in commits))
        self.assertTrue(any("post-migration status change" in s for _, s in commits))

    def test_task_file_dates_cover_legacy_paths(self):
        """git_dates maps .agentflow/tasks history onto the migrated .agentsflower path."""
        with patch.object(dashboard, "ROOT", self.repo), \
                patch.object(dashboard, "TASKS_REL", ".agentsflower/tasks"):
            first, last = dashboard.git_dates()
        rel = ".agentsflower/tasks/T-001-a.md"
        self.assertEqual(first.get(rel), self.pre_ts)
        self.assertIn(rel, last)

    def test_empty_and_legacy_only_histories_degrade_deterministically(self):
        """No ledger commits and a legacy-only ledger both yield empty, crash-free data."""
        empty_repo = Path(self.temp.name) / "empty"
        empty_repo.mkdir()
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
        subprocess.run(["git", "-C", str(empty_repo), "init", "-q"], env=env, capture_output=True)
        with patch.object(dashboard, "ROOT", empty_repo):
            self.assertEqual(dashboard.history(), ({}, [], []))
            self.assertEqual(dashboard.git_dates(), ({}, {}))
        with patch.object(dashboard, "ROOT", self.repo), \
                patch.object(dashboard, "LEDGER_REL", ".agentflow/state/tasks.md"):
            timeline, edges, commits = dashboard.history()
        self.assertIn("T-001", timeline)  # legacy-only layout still replays
        self.assertEqual(len([e for e in edges if e["kind"] == "dep"]), 1)


class SparseInputTests(unittest.TestCase):
    """C-03: sparse/malformed task inputs degrade to empty/N-A states, never a crash."""

    def test_build_tasks_tolerates_missing_ledger_columns(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name)
        rows = [{"ID": "T-9"},                                        # only an ID
                {"ID": "T-10", "Title": "", "Status": "mystery"},     # unknown status word
                {"Stage": "2", "Title": "no id at all"}]              # missing ID
        with patch.object(dashboard, "ROOT", base), patch.object(dashboard, "OUT", base / "out"):
            tasks, _ = dashboard.build_tasks(rows, {}, {}, {})
            dashboard.link_checks(tasks)
            graph = dashboard.finish_graph(tasks, {}, [], [], [], [])
        self.assertIn("T-9", tasks)
        self.assertEqual(tasks["T-9"]["status"], "")                  # unknown -> raw, not invented
        self.assertEqual(tasks["T-10"]["status"], "mystery")
        for t in graph["tasks"]:
            self.assertIn("c0", t)
            self.assertIn("chain", t)
            self.assertIn("status", t)


class UsageMetricsTests(unittest.TestCase):
    """C-04/C-05: aggregate model/platform usage, time, cost and plan-vs-fact."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        self.rt = self.base / ".runtime"
        self.td = self.base / "tasks"
        self.rt.mkdir(parents=True)
        self.td.mkdir()

    def tearDown(self):
        self.temp.cleanup()

    def usage(self):
        problems = []
        with patch.object(dashboard, "RUNTIME", self.rt), \
                patch.object(dashboard, "TASKS", self.td):
            return dashboard.usage_metrics({"T-1": {}, "T-2": {}, "T-3": {}}, problems)

    def test_aggregates_models_platforms_and_plan_vs_fact(self):
        (self.rt / "T-1.json").write_text(json.dumps({"attempts": [
            {"n": 1, "tool": "devin", "effectiveModel": "swe-2-high",
             "startedAt": "2026-10-20T00:00:00Z", "finishedAt": "2026-10-20T00:10:00Z",
             "input_tokens": 100, "output_tokens": 200, "cost_usd": 0.01}]}), encoding="utf-8")
        (self.rt / "T-2.json").write_text(json.dumps({"attempts": [
            {"n": 1, "tool": "ollama", "model": "qwen2.5-coder",
             "startedAt": "2026-10-20T01:00:00Z", "finishedAt": "2026-10-20T01:05:00Z"}]}), encoding="utf-8")
        (self.td / "T-1.plan.json").write_text(json.dumps(
            {"planned_tokens": 5000, "planned_cost_usd": 0.02}), encoding="utf-8")
        u = self.usage()
        self.assertEqual(u["attempts"], 2)
        self.assertEqual(u["tasksWithTelemetry"], 2)
        self.assertEqual(u["executionSeconds"], 900.0)
        models = {m["model"]: m for m in u["models"]}
        self.assertEqual(models["swe-2-high"]["costUsd"], 0.01)
        self.assertEqual(models["swe-2-high"]["tokens"], 300)
        self.assertIsNone(models["qwen2.5-coder"]["costUsd"])   # unrecorded -> N/A, not $0
        self.assertIsNone(models["qwen2.5-coder"]["tokens"])
        plats = {p["tool"]: p for p in u["platforms"]}
        self.assertEqual(plats["devin"]["attempts"], 1)
        self.assertEqual(plats["devin"]["seconds"], 600.0)
        self.assertEqual(u["plan"], {"tasks": 1, "tokens": 5000, "costUsd": 0.02})
        self.assertEqual(u["fact"]["tasks"], 2)
        self.assertEqual(u["fact"]["tokens"], 300)
        self.assertEqual(u["fact"]["costUsd"], 0.01)

    def test_absent_runtime_and_plans_is_not_recorded(self):
        with patch.object(dashboard, "RUNTIME", self.base / "nope"), \
                patch.object(dashboard, "TASKS", self.base / "alsonope"):
            self.assertIsNone(dashboard.usage_metrics({"T-1": {}}, []))

    def test_malformed_records_do_not_crash(self):
        (self.rt / "T-1.json").write_text("{ not json", encoding="utf-8")
        (self.rt / "T-2.json").write_text(json.dumps({"attempts": "not-a-list"}), encoding="utf-8")
        u = self.usage()
        self.assertEqual(u["attempts"], 0)
        self.assertEqual(u["tasksWithTelemetry"], 0)
        self.assertIsNone(u["fact"]["costUsd"])

    def test_unrecorded_duration_is_null_not_zero(self):
        """T-268: attempts without any recorded duration -> N/A, never a
        fabricated 0; recorded token/cost fields stay unaffected."""
        (self.rt / "T-1.json").write_text(json.dumps({"attempts": [
            {"n": 1, "tool": "devin", "effectiveModel": "swe-2-high",
             "input_tokens": 10, "output_tokens": 20, "cost_usd": 0.001}]}), encoding="utf-8")
        u = self.usage()
        self.assertIsNone(u["executionSeconds"])
        models = {m["model"]: m for m in u["models"]}
        self.assertIsNone(models["swe-2-high"]["seconds"])
        self.assertEqual(models["swe-2-high"]["tokens"], 30)
        self.assertAlmostEqual(models["swe-2-high"]["costUsd"], 0.001, places=6)

    def test_partial_duration_records_sum_only_what_was_recorded(self):
        """T-268: a recorded duration aggregates; the model without one shows N/A."""
        (self.rt / "T-1.json").write_text(json.dumps({"attempts": [
            {"n": 1, "tool": "devin", "effectiveModel": "swe-2-high",
             "startedAt": "2026-10-20T00:00:00Z", "finishedAt": "2026-10-20T00:10:00Z"}]}), encoding="utf-8")
        (self.rt / "T-2.json").write_text(json.dumps({"attempts": [
            {"n": 1, "tool": "ollama", "model": "qwen2.5-coder"}]}), encoding="utf-8")
        u = self.usage()
        self.assertEqual(u["executionSeconds"], 600.0)
        models = {m["model"]: m for m in u["models"]}
        self.assertEqual(models["swe-2-high"]["seconds"], 600.0)
        self.assertIsNone(models["qwen2.5-coder"]["seconds"])
        plats = {p["tool"]: p for p in u["platforms"]}
        self.assertIsNone(plats["ollama"]["seconds"])

    def test_usage_block_present_in_demo_payload(self):
        g, _, _ = dashboard.demo_graph()
        self.assertIn("usage", g)
        self.assertIn("models", g["usage"])


class GraphPayloadInvariantTests(unittest.TestCase):
    """C-02: every field the graph page dereferences exists and parses."""

    def test_payload_invariants_hold_for_demo(self):
        g, _, _ = dashboard.demo_graph()
        ids = {t["id"] for t in g["tasks"]}
        for t in g["tasks"]:
            self.assertTrue(t["timeline"], t["id"])
            for ts, _st in t["timeline"]:
                self.assertIsNotNone(dashboard._iso_dt(ts), (t["id"], ts))
            self.assertIsNotNone(dashboard._iso_dt(t["createdAt"]), t["id"])
            if t["endAt"] is not None:
                self.assertIsNotNone(dashboard._iso_dt(t["endAt"]), t["id"])
        for e in g["edges"]:
            self.assertIn(e["from"], ids)
            self.assertIn(e["to"], ids)


if __name__ == "__main__":
    unittest.main()
