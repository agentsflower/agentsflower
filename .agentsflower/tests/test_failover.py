import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

TOOLS_DIR = Path(__file__).resolve().parent.parent / "tools"
sys.path.insert(0, str(TOOLS_DIR))

import failover
import machine_capacity
import route

_TOOL_ENV = ("AGENTFLOW_DEVIN", "AGENTFLOW_CLAUDE", "AGENTFLOW_CODEX", "AGENTFLOW_AGY")


def _probe(online=True, models=None):
    return [{
        "id": "ollama",
        "name": "Ollama Local Runtime",
        "base_url": "http://127.0.0.1:11434",
        "type": "ollama",
        "online": online,
        "models": models or [],
        "error": None if online else "Connection refused or timed out",
    }]


class _IsolatedEnv:
    """Shared fixture: an empty hold registry, no AGENTFLOW_<TOOL> overrides, a live
    local runtime probe, and devin as the only CLI on PATH (codex/claude/agy have
    no executable)."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        # an isolated, initially empty hold registry: nothing is held unless the test records it
        self._env = mock.patch.dict(os.environ, {"AGENTFLOW_MACHINE_STATE_DIR": self.tmp.name})
        self._env.start()
        self.addCleanup(self._env.stop)
        saved = {k: os.environ.pop(k) for k in _TOOL_ENV if k in os.environ}
        self.addCleanup(os.environ.update, saved)
        # a live local runtime with a preferred model, unless a test overrides it
        self._probe_patch = mock.patch.object(
            failover.local_adapter, "probe_all_runtimes",
            return_value=_probe(True, [{"id": "deepseek-r1:8b"}]))
        self.probe_mock = self._probe_patch.start()
        self.addCleanup(self._probe_patch.stop)
        # devin's CLI exists, codex/claude do not; AGENTFLOW_<TOOL> overrides are unset above
        self._which_patch = mock.patch(
            "shutil.which", side_effect=lambda name: "/fake/devin" if name == "devin" else None)
        self._which_patch.start()
        self.addCleanup(self._which_patch.stop)


class TestFailoverStatus(_IsolatedEnv, unittest.TestCase):
    """Truthful reserve status: a cloud tier is never 'online' without evidence;
    held, missing and unknown reserves stay distinguishable; the local tier keeps
    reporting the real probe result."""

    def _tiers(self, status):
        return {t["tier"]: t for t in status["tiers"]}

    def _candidate(self, tier, tool, model):
        return next(c for c in tier["candidates"]
                    if c["tool"] == tool and c["model"] == model)

    def test_cloud_tiers_never_claim_online_without_check(self):
        status = failover.get_failover_status()
        tiers = self._tiers(status)
        for num in (1, 2):
            self.assertIsNot(tiers[num]["online"], True, f"cloud tier {num} must not claim online")
        self.assertEqual(tiers[1]["online"], "unknown")
        self.assertEqual(tiers[1]["basis"], "no live check performed")
        self.assertEqual(self._candidate(tiers[1], "devin", "swe-2-high")["state"], "unknown")
        json.dumps(status)  # the --json path stays serializable

    def test_held_reserve_is_distinguished(self):
        machine_capacity.record_limit(
            "devin", datetime.now(timezone.utc) + timedelta(hours=1), "devin")
        status = failover.get_failover_status()
        tiers = self._tiers(status)
        held = self._candidate(tiers[1], "devin", "swe-2-high")
        self.assertEqual(held["state"], "held")
        self.assertIn("limited until", held["detail"])
        # a group-scoped hold does not condemn models whose real group is unknown,
        # and the other candidates keep their own states
        self.assertEqual(self._candidate(tiers[2], "devin", "kimi-k3")["state"], "unknown")
        self.assertEqual(self._candidate(tiers[1], "claude", "claude-3-7-sonnet")["state"], "missing")
        # every tier-1 candidate is held or missing: the tier cannot serve as a reserve
        self.assertIs(tiers[1]["online"], False)
        self.assertEqual(tiers[2]["online"], "unknown")

    def test_missing_states_are_distinguished(self):
        status = failover.get_failover_status()
        tiers = self._tiers(status)
        codex = self._candidate(tiers[2], "codex", "gpt-6.1-sol")
        claude = self._candidate(tiers[1], "claude", "claude-3-7-sonnet")
        self.assertEqual(codex["state"], "missing")
        self.assertTrue(codex["detail"])
        self.assertEqual(claude["state"], "missing")
        self.assertIn("no claude executable", claude["detail"])
        states = {c["state"] for t in (tiers[1], tiers[2]) for c in t["candidates"]}
        self.assertEqual(states, {"unknown", "missing"})

    def test_local_tier_reflects_the_probe(self):
        status = failover.get_failover_status()
        tier3 = self._tiers(status)[3]
        self.assertIs(tier3["online"], True)
        self.assertEqual(tier3["basis"], "probe")
        self.assertEqual(tier3["best_model"], "deepseek-r1:8b")
        self.assertTrue(tier3["runtimes"][0]["online"])

    def test_local_tier_offline_when_nothing_answers(self):
        self.probe_mock.return_value = _probe(False)
        status = failover.get_failover_status()
        tier3 = self._tiers(status)[3]
        self.assertIs(tier3["online"], False)
        self.assertIs(status["local_available"], False)
        self.assertEqual(tier3["best_model"], "None online")

    def test_main_status_output_stays_consumable(self):
        machine_capacity.record_limit(
            "devin", datetime.now(timezone.utc) + timedelta(hours=1), "devin")
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(failover.main(["status"]), 0)
        text = out.getvalue()
        self.assertIn("Online:", text)
        self.assertIn("[held]", text)
        self.assertIn("[missing]", text)


class TestSharedFailoverResolution(_IsolatedEnv, unittest.TestCase):
    """T-355 U-01..U-04: resolve_failover_candidate draws from
    route.shared_failover_candidates - one selection source with routing.
    The static FAILOVER_TIERS would have offered codex for a devin failure;
    the shared source never does when codex has no executable, and held
    groups are skipped or reported with routing's own state/reason."""

    CFG = {
        "floor": {"option": "devin-prime", "effort": "high"},
        "prefer": ["devin"],
        "recommended": {"high": ["devin-prime"], "default": ["devin-prime"]},
        "options": {
            "devin-prime": {"tool": "devin", "model": "swe-prime", "quota_group": "devin",
                            "efforts": ["low", "medium", "high", "xhigh", "max", "ultra"]},
            "devin-backup": {"tool": "devin", "model": "gem-backup",
                             "quota_group": "devin-backup",
                             "efforts": ["low", "medium", "high"]},
            "codex-remote": {"tool": "codex", "model": "gpt-remote", "quota_group": "codex",
                             "efforts": ["high", "xhigh", "max", "ultra"]},
            "agy-eol": {"tool": "agy", "model": "gem-eol", "quota_group": "agy",
                        "until": "2020-01-01", "efforts": ["high"]},
        },
    }

    def _resolve(self, tool, model="", cfg=None):
        return failover.resolve_failover_candidate(
            tool, model, "quota", cfg=self.CFG if cfg is None else cfg)

    def test_first_usable_candidate_follows_shared_order(self):
        res = self._resolve("agy", "gem-x")
        self.assertEqual((res["tool"], res["model"], res["tier"], res["option"]),
                         ("devin", "swe-prime", "high", "devin-prime"),
                         "the shared admission order decides: preferred CLI first")
        self.assertEqual(res["type"], "cloud")
        self.assertIn("Failover from agy", res["reason"])

    def test_failed_tool_model_pair_is_never_reoffered(self):
        res = self._resolve("devin", "swe-prime")
        self.assertEqual((res["option"], res["tool"], res["model"]),
                         ("devin-backup", "devin", "gem-backup"),
                         "the failed pair is skipped; the next usable candidate serves")

    def test_unsupported_backend_is_never_returned(self):
        # the static table's tier-2 answer to a devin failure was codex; with no codex
        # executable the shared source marks it 'missing' and it can never be returned
        self.probe_mock.return_value = _probe(False)
        res = self._resolve("devin", "swe-prime",
                            cfg={**self.CFG, "options": {"codex-remote": self.CFG["options"]["codex-remote"]}})
        self.assertEqual(res["tool"], "wait")
        codex = next(c for c in res["candidates"] if c["tool"] == "codex")
        self.assertEqual((codex["state"], codex["reason"]), ("missing", "no codex executable"))

    def test_held_candidates_are_skipped_for_the_next_usable(self):
        machine_capacity.record_limit(
            "devin", datetime.now(timezone.utc) + timedelta(hours=1), "devin")
        res = self._resolve("agy", "gem-x")
        self.assertEqual((res["option"], res["model"]), ("devin-backup", "gem-backup"),
                         "a held quota group is skipped, not offered")

    def test_wait_reports_routing_states_identically(self):
        self.probe_mock.return_value = _probe(False)
        end = datetime.now(timezone.utc) + timedelta(hours=1)
        machine_capacity.record_limit("devin", end, "devin-backup")
        res = self._resolve("devin", "swe-prime")
        self.assertEqual(res["tool"], "wait")
        shared = route.shared_failover_candidates(self.CFG)
        expected = {c["option"]: (c["state"], c["reason"], c["held_until"])
                    for c in shared["candidates"]}
        reported = {c["option"]: (c["state"], c["reason"], c["held_until"])
                    for c in res["candidates"]}
        self.assertEqual(reported, expected,
                         "the wait result reports each candidate exactly as routing does")
        self.assertEqual(reported["devin-backup"][0], "held")
        self.assertIn("limited until", reported["devin-backup"][1])
        self.assertTrue(next(c for c in res["candidates"]
                             if c["option"] == "devin-prime")["failed"])
        self.assertEqual(res["excluded"]["agy-eol"], "until 2020-01-01 has passed")

    def test_local_fallback_when_cloud_is_exhausted(self):
        end = datetime.now(timezone.utc) + timedelta(hours=1)
        machine_capacity.record_limit("devin", end, "devin")
        machine_capacity.record_limit("devin", end, "devin-backup")
        res = self._resolve("devin", "swe-prime")
        self.assertEqual((res["tool"], res["type"], res["tier"]),
                         ("local", "local_zero_cost", 3))
        self.assertEqual(res["model"], "deepseek-r1:8b")

    def test_empty_catalog_degrades_honestly(self):
        res = self._resolve("devin", "swe-prime", cfg={})
        self.assertEqual(res["tool"], "local",
                         "no catalogue: no candidates, the local emergency fallback serves")

    def test_real_catalog_never_reoffers_the_failed_pair(self):
        # the live model-options.json through route._config(): devin's CLI exists in the
        # fixture, every other tool is 'missing', and the failed pair stays skipped
        res = failover.resolve_failover_candidate("devin", "swe-2-high", "quota")
        self.assertEqual(res["tool"], "devin")
        self.assertNotEqual(res["model"], "swe-2-high")


class TestSwitchHandoverMessage(unittest.TestCase):
    """T-257 H-01..H-03: the failover/switch message is produced only for a real
    supported transition to a different candidate and carries the previous
    attempt's saved context - a no-switch path appends nothing."""

    def test_is_candidate_switch(self):
        self.assertTrue(failover.is_candidate_switch({"tool": "devin"}, {"tool": "codex"}))
        self.assertTrue(failover.is_candidate_switch({"tool": "devin"}, {"tool": "manual"}))
        self.assertFalse(failover.is_candidate_switch({"tool": "devin"}, {"tool": "devin"}))
        self.assertFalse(failover.is_candidate_switch({"tool": "devin"}, None))
        self.assertFalse(failover.is_candidate_switch(None, {"tool": "codex"}))
        self.assertFalse(failover.is_candidate_switch({}, {"tool": "codex"}))

    def test_no_switch_returns_the_history_unchanged(self):
        hist = [{"role": "user", "content": "do T"}]
        for to in ({"tool": "devin", "model": "swe-2-high"}, {"tool": "devin"}, None, {}):
            with self.subTest(to=to):
                out = failover.transfer_session_context(hist, "devin", to)
                self.assertEqual(out, hist)
                self.assertIsNot(out, hist)  # a copy, not a mutated original
        self.assertEqual(len(hist), 1)

    def test_a_real_switch_appends_the_notice_with_saved_context(self):
        hist = [{"role": "user", "content": "do T"}]
        saved = "attempt 1 ended 'limit'; drafts preserved: 1 modified + 2 untracked"
        out = failover.transfer_session_context(
            hist, "devin", {"tool": "codex", "model": "gpt-x"}, saved=saved)
        self.assertEqual(len(out), 2)
        notice = out[-1]
        self.assertEqual(notice["role"], "system")
        self.assertIn("devin", notice["content"])
        self.assertIn("codex", notice["content"])
        self.assertIn(saved, notice["content"])
        self.assertNotIn("seamlessly migrated", notice["content"])
        self.assertNotIn("Full conversation and task contract preserved", notice["content"])

    def test_failover_notice_is_empty_without_a_real_transition(self):
        self.assertEqual(failover.failover_notice({"tool": "devin"}, {"tool": "devin"}), "")
        notice = failover.failover_notice({"tool": "devin"}, {"tool": "agy", "model": "gem-x"})
        self.assertIn("devin", notice)
        self.assertIn("agy/gem-x", notice)


if __name__ == "__main__":
    unittest.main()
