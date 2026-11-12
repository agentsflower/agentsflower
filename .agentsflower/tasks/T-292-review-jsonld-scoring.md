# T-292: Review meaningful JSON-LD scoring (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Verifies: T-272 @ 2892dcc68787f37bc5aa8a16993c0138d9ad8ad1
Independent check: none - independent reviewer

## Goal

Independent code review of T-272's artifact at the exact SHA
`2892dcc68787f37bc5aa8a16993c0138d9ad8ad1` in a fresh detached checkout.
This is REVIEW, not functional testing: read the diff closely and judge
scope fidelity, regression coverage quality, and hidden behavior.
Report findings; do not modify anything.

## Acceptance criteria

- [ ] R-01: Scope fidelity - every changed file is inside the task's
  Allowed list (geo_audit.py + focused tests/docs); nothing else changed.
- [ ] R-02: No weakened or deleted tests; new coverage genuinely
  exercises empty vs meaningful vs array/graph shapes.
- [ ] R-03: Meaningfulness logic is semantically real: entities counted
  by @type presence/shape, not just non-empty dict; arrays and @graph
  traversed; edge cases (null, string, {"a":1} non-entity) don't
  falsely score.
- [ ] R-04: The heuristic label is truthful (not presented as a
  definitive structured-data validity metric).
- [ ] R-05: No hidden behavior: no unrelated edits, no debug leftovers,
  no fabricated benchmark data, no commented-out logic.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_geo_audit.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_geo_audit.py"` -> pass (8 passed / 0 failed)
- `git diff --check` -> pass
Criteria:
- R-01: pass - commit 2892dcc changes exactly 3 files, all inside Allowed: .agentsflower/skills/geo-seo-audit/scripts/geo_audit.py, .agentsflower/skills/geo-seo-audit/SKILL.md, .agentsflower/tests/test_geo_audit.py (git show --stat)
- R-02: pass - test_geo_audit.py is a new file; no test weakened or deleted; 8 executing cases cover empty {}, typeless dict, typed dict, top-level array, @graph, malformed, missing block, heuristic label; all green (evidence: .agentsflower/tasks/.runtime/T-292.evidence/check-test-geo-audit.txt)
- R-03: pass - jsonld_entities() flattens top-level dicts, top-level arrays and @graph items; scoring counts only entities with a truthy @type; independent probe: null, "string", 42, {"a":1}, [], arrays of non-dicts, empty-@type string/array, non-list @graph all score 5 with a not-counted note; typed dict, array of entities, @graph, @graph-inside-array, typed-outer-plus-graph all score 25 (evidence: .agentsflower/tasks/.runtime/T-292.evidence/edge-cases.txt)
- R-04: pass - report gains score_basis "heuristic estimate from rule-based presence checks, not a verified quality measurement" (geo_audit.py:234); CLI score line labeled "(heuristic estimate)" (geo_audit.py:282); SKILL.md:31 labels the composite score a heuristic estimate
- R-05: pass - no unrelated edits, no debug leftovers, no commented-out logic, no fabricated benchmark data; git diff --check also clean on range 2892dcc^..2892dcc
Observations (not defects):
- @graph nested inside a @graph item is not traversed (scores 5); jsonld_entities flattens only first-level @graph - a rare non-standard shape; the contract's @graph wording is satisfied at the first level.
- structured_data score remains binary 5/25; the entity count only feeds notes - consistent with the goal that empty/typeless JSON-LD must not max the category.
- the per-entity note keeps pre-existing wording "Schema.org JSON-LD entity verified"; it asserts @type presence, and score_basis plus SKILL.md correctly disclaim verified quality.
New defects (outside the task):
- none
Cannot verify, needs:
- nothing
Proposed memory updates:
- none
