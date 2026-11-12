# T-272: Meaningful JSON-LD scoring (F19a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-272-meaningful-jsonld-scoring
Worktree: E:/Projects/AgentFlow/worktrees/t-272-meaningful-jsonld-scoring
Resume: none

## Goal

Make the geo-seo-audit structured-data score honest. Today any JSON-LD
`dict` - including `{}` or an unrelated object - increments `valid_schemas`
and earns the full 25 points, while a top-level JSON-LD array or a
`{"@graph": [...]}` graph (the standard WordPress/entity-graph form) is
silently ignored. Score real schema entities only: a dict earns credit when
it carries a meaningful `@type` (directly or inside `@graph`); top-level
arrays of entities are supported; empty or typeless JSON-LD does not max the
category. Also present the composite score as the heuristic it is - the
output already has `notes`; label the score basis so a caller cannot read a
verified/trustworthy signal into a heuristic estimate.

## Read first

- `.agentsflower/skills/geo-seo-audit/scripts/geo_audit.py`
- `.agentsflower/skills/geo-seo-audit/SKILL.md`
- existing `.agentsflower/tests/test_geo*` files (if any) for test style

## Allowed files

- `.agentsflower/skills/geo-seo-audit/scripts/geo_audit.py`
- `.agentsflower/tests/test_geo_audit.py`
- `.agentsflower/skills/geo-seo-audit/SKILL.md`

## Do not touch

- Other skills, tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] J-01: An empty `{}` or typeless JSON-LD block does NOT earn the full
  structured-data score; a dict with a real `@type` does.
- [ ] J-02: Top-level JSON-LD arrays and `{"@graph": [...]}` entities are
  parsed and counted; entities inside `@graph` with real `@type`s earn
  credit.
- [ ] J-03: Invalid JSON-LD still degrades gracefully (parse-error note,
  reduced score, no crash); missing JSON-LD keeps the 0-score path.
- [ ] J-04: The reported score/verdict is labelled as a heuristic estimate
  (field, note, or doc wording) rather than presented as verified fact.
- [ ] J-05: Regression coverage in `test_geo_audit.py` executes nonzero
  cases for each criterion (positive entity, empty object, array, @graph,
  malformed).

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_geo_audit.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
