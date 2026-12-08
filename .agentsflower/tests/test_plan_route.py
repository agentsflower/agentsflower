"""Planning advice uses Jev's existing typed questions and never selects a worker task."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

FLOW = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(FLOW / "tools"))
import plan_route  # noqa: E402


class PlanningRouteTests(unittest.TestCase):
    def test_recommends_primary_backup_and_compares_current_chat(self):
        config = {"policy": "best fit", "options": {
            "codex-x": {"tool": "codex", "model": "gpt-6.1-sol", "efforts": ["medium", "high"]},
            "devin-x": {"tool": "devin", "model_by_effort": {"medium": "swe-2-medium", "high": "swe-2-high"}}}}
        calls = []

        def fake(state, questions, key, model):
            calls.append((state, questions, key, model))
            return {"option": {"choice": "codex-x", "confidence": 0.95,
                               "probabilities": {"codex-x": 0.8, "devin-x": 0.2}},
                    "effort": {"choice": "high", "confidence": 0.96},
                    "complexity": {"score": 1.2, "confidence": 0.9}}, \
                   {"model": "jev-1.13.0", "requestId": "req-plan", "usage": {"input_tokens": 100}}

        with patch.object(plan_route.route, "cli_usable", return_value=True):
            result = plan_route.recommend("Plan the migration", config, "codex", "gpt-6.1-sol", fake, "test-key")
        self.assertEqual(result["tool"], "codex")
        self.assertEqual((result["backupTool"], result["backupModel"]), ("devin", "swe-2-high"))
        self.assertTrue(result["matchesCurrent"])
        self.assertNotIn("Plan the migration", str(result), "only a goal hash is logged")
        self.assertEqual(calls[0][0]["planning"]["goal"], "Plan the migration")
        self.assertEqual(sorted(calls[0][1]), ["complexity", "effort", "option"])

    def test_kind_reaches_the_jev_state_and_result(self):
        """B-07: decision difficulty is expressible: --kind tags the Jev state, the effort question's
        note, and the recorded recommendation. 'plan' stays the default; nothing forces low effort."""
        config = {"policy": "best fit", "options": {
            "codex-x": {"tool": "codex", "model": "gpt-6.1-sol", "efforts": ["low", "medium", "high"]}}}
        calls = []

        def fake(state, questions, key, model):
            calls.append((state, questions))
            return {"option": {"choice": "codex-x", "confidence": 0.95,
                               "probabilities": {"codex-x": 1.0}},
                    "effort": {"choice": "low", "confidence": 0.9},
                    "complexity": {"score": 0.4, "confidence": 0.9}}, \
                {"model": "jev-1.13.0", "requestId": "req-plan-kind"}

        with patch.object(plan_route.route, "cli_usable", return_value=True):
            result = plan_route.recommend("Plan the migration", config, asker=fake, kind="dispatch")
        self.assertEqual(result["kind"], "dispatch")
        self.assertEqual(calls[0][0]["planning"]["kind"], "dispatch")
        self.assertIn("dispatch", str(calls[0][1]["effort"]["instructions"]))
        self.assertEqual(result["effort"], "low")  # Jev chose it; the kind never forces a tier
        with patch.object(plan_route.route, "cli_usable", return_value=True):
            result = plan_route.recommend("Plan the migration", config, asker=fake)
        self.assertEqual(result["kind"], "plan")
        self.assertNotIn("dispatch", str(calls[1][1]["effort"]["instructions"]))

    def test_a_divergent_pick_never_borrows_the_top_answers_confidence(self):
        """T-225 C-07: the planning recommendation follows the same rule as route.py - at 1%, 2%
        or 4% a policy-preferred candidate that is not Jev's pick lands in the medium band; the
        reported option confidence priced a different answer and must not be borrowed."""
        config = {"policy": "prefer devin", "prefer": ["devin"], "options": {
            "codex-x": {"tool": "codex", "model": "gpt-6.1-sol", "efforts": ["medium", "high"]},
            "devin-x": {"tool": "devin", "model_by_effort": {"medium": "swe-2-medium", "high": "swe-2-high"}}}}
        for top, sel, jev_conf in ((0.99, 0.01, 0.98), (0.98, 0.02, 0.96), (0.96, 0.04, 0.92)):
            with self.subTest(selected_probability=sel):
                def fake(state, questions, key, model):
                    return {"option": {"choice": "codex-x", "confidence": jev_conf,
                                       "probabilities": {"codex-x": top, "devin-x": sel}},
                            "effort": {"choice": "high", "confidence": 0.96},
                            "complexity": {"score": 0.4, "confidence": 0.9}}, \
                           {"model": "jev-1.13.0", "requestId": "req-plan-div"}
                with patch.object(plan_route.route, "cli_usable", return_value=True):
                    result = plan_route.recommend("Plan the migration", config, asker=fake)
                self.assertEqual((result["choice"], result["jevChoice"]), ("devin-x", "codex-x"))
                self.assertEqual(result["band"], "medium")
                self.assertAlmostEqual(result["confidence"], 0.5,
                                       msg="the pick's own ~nothing price floors it at the medium band")
                self.assertAlmostEqual(result["selectedProbability"], sel)


class PricingProvenanceTests(unittest.TestCase):
    """T-267: no arbitrary pricing - a price is reported only with a documented
    source + as-of date; an unsourced model resolves to the unknown marker."""

    def test_sourced_price_carries_provenance(self):
        pricing = plan_route.lookup_model_pricing("claude-opus-5.5", tool="claude", config={})
        self.assertEqual(pricing["rate_per_1m"], 15.0)
        self.assertTrue(pricing["price_known"])
        self.assertTrue(pricing["source"])
        self.assertTrue(pricing["as_of"])

    def test_unsourced_model_resolves_to_unknown_never_a_guess(self):
        # these used to hit the family heuristics or the flat 2.5 catch-all
        for name in ("brand-new-model-9", "my-sonnet-clone", "gpt-9-ultra"):
            with self.subTest(model=name):
                pricing = plan_route.lookup_model_pricing(name, tool="devin", config={})
                self.assertFalse(pricing["price_known"])
                self.assertIsNone(pricing["rate_per_1m"])
                self.assertIsNone(pricing["input_per_1m"])
                self.assertIsNone(pricing["output_per_1m"])
                self.assertIsNone(pricing["source"])

    def test_estimate_distinguishes_unknown_price_from_free(self):
        unknown = plan_route.estimate_task_budget(
            prompt_text="x", effort="low", model="brand-new-model-9",
            tool="devin", config={})
        self.assertIsNone(unknown["planned_cost_usd"])
        self.assertFalse(unknown["price_known"])

        free = plan_route.estimate_task_budget(
            prompt_text="x", effort="low", model="qwen2.5-coder",
            tool="ollama", config={})
        self.assertEqual(free["planned_cost_usd"], 0.0)
        self.assertTrue(free["price_known"])
        self.assertTrue(free["free"])
        self.assertTrue(free["price_source"])

    def test_operator_declared_prices_name_their_file_as_source(self):
        cfg = {"options": {"custom": {"tool": "devin", "model": "m-x",
                                     "pricing": {"rate_per_1m": 4.0, "as_of": "2026-01-01"}}}}
        pricing = plan_route.lookup_model_pricing("m-x", tool="devin", config=cfg)
        self.assertTrue(pricing["price_known"])
        self.assertEqual(pricing["rate_per_1m"], 4.0)
        self.assertEqual(pricing["as_of"], "2026-01-01")
        self.assertIn("model-options.json", pricing["source"])


if __name__ == "__main__":
    unittest.main()
