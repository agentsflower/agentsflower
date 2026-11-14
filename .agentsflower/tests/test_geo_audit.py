"""Unit tests for geo-seo-audit structured-data (JSON-LD) scoring."""
import importlib.util
import unittest
from pathlib import Path

FLOW = Path(__file__).resolve().parents[1]
GEO_AUDIT_SCRIPT = FLOW / "skills" / "geo-seo-audit" / "scripts" / "geo_audit.py"

spec = importlib.util.spec_from_file_location("geo_audit", GEO_AUDIT_SCRIPT)
geo_audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(geo_audit)


def audit_with_jsonld(*blocks):
    scripts = "".join(
        f'<script type="application/ld+json">{b}</script>' for b in blocks
    )
    html_text = (
        f"<html><head>{scripts}</head>"
        "<body><h1>Title</h1><main><h2>Section</h2></main></body></html>"
    )
    return geo_audit.audit_html_content(html_text, "test")


def sd(report):
    return report["categories"]["structured_data"]


class StructuredDataScoringTests(unittest.TestCase):
    def test_typed_dict_earns_full_score(self):
        report = audit_with_jsonld(
            '{"@context": "https://schema.org", "@type": "WebPage", "name": "x"}'
        )
        self.assertEqual(sd(report)["score"], 25)

    def test_empty_object_does_not_earn_full_score(self):
        report = audit_with_jsonld("{}")
        self.assertLess(sd(report)["score"], 25)
        self.assertGreater(sd(report)["score"], 0)

    def test_typeless_object_does_not_earn_full_score(self):
        report = audit_with_jsonld(
            '{"@context": "https://schema.org", "name": "x"}'
        )
        self.assertLess(sd(report)["score"], 25)

    def test_top_level_array_entities_counted(self):
        report = audit_with_jsonld(
            '[{"@type": "Organization"}, {"@type": "WebSite"}]'
        )
        self.assertEqual(sd(report)["score"], 25)
        notes = " ".join(sd(report)["notes"])
        self.assertIn("Organization", notes)
        self.assertIn("WebSite", notes)

    def test_graph_entities_counted(self):
        report = audit_with_jsonld(
            '{"@context": "https://schema.org", "@graph": '
            '[{"@type": "WebSite"}, {"@type": "Organization"}]}'
        )
        self.assertEqual(sd(report)["score"], 25)
        notes = " ".join(sd(report)["notes"])
        self.assertIn("WebSite", notes)
        self.assertIn("Organization", notes)

    def test_malformed_jsonld_degrades_gracefully(self):
        report = audit_with_jsonld("{not valid json")
        self.assertLess(sd(report)["score"], 25)
        self.assertGreater(sd(report)["score"], 0)
        notes = " ".join(sd(report)["notes"]).lower()
        self.assertIn("parse error", notes)

    def test_missing_jsonld_scores_zero(self):
        report = audit_with_jsonld()
        self.assertEqual(sd(report)["score"], 0)

    def test_score_labelled_as_heuristic(self):
        report = audit_with_jsonld(
            '{"@context": "https://schema.org", "@type": "WebPage"}'
        )
        self.assertIn("heuristic", str(report.get("score_basis", "")).lower())


if __name__ == "__main__":
    unittest.main()
