# T-443: Review graft analysis status (review tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-260
Independent check: none
Branch: t-443-review-t260
Worktree: E:/Projects/AgentFlow/worktrees/t-443-review-t260
Resume: none
Verifies: T-260 @ 952149fd81e5a06448426305e76fa92dcadc2c82

## Goal

Independently review T-260 artifact 952149fd81e5a06448426305e76fa92dcadc2c82: the graft status contract
(ok/empty/error/unavailable) is consistent across all graft.py analysis entry
points, graft_blast_radius keeps its list contract for gate.py, Studio labels
fallback instead of silently degrading, and the new tests discriminate (would fail
pre-change). Read the diff and code yourself.

## Read first

- `.agentsflower/tasks/T-260-graft-analysis-status.md` (contract under test, Result at 952149fd81e5a06448426305e76fa92dcadc2c82)
- `.agentsflower/tools/graft.py` (_cmd_status, graft_blast_radius_detailed)
- `.agentsflower/tools/studio.py` (compute_conversation_blast_radius)

## Allowed files

- `.agentsflower/tasks/.runtime/T-443.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests` (in a checkout of 952149fd81e5a06448426305e76fa92dcadc2c82)

## Acceptance criteria

- R-01: [review] every graft.py analysis helper surfaces a status, and no path reports erroring/missing graft as healthy-empty
- R-02: [review] graft_blast_radius retains its list contract (gate.py compat) while graft_blast_radius_detailed carries status; consumers use the right one
- R-03: [review] Studio fallback labelling is unambiguous (engine name + graft_status/error fields + summary text); endpoint semantics otherwise unchanged
- R-04: [review] new tests are discriminating (nonzero error-vs-empty cases, would fail pre-change); only Allowed files changed; suite clean at 952149fd81e5a06448426305e76fa92dcadc2c82

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (942 passed / 0 failed, 6 skipped) at detached HEAD 952149fd81e5a06448426305e76fa92dcadc2c82; evidence: .agentsflower/tasks/.runtime/T-443.evidence/T-443.unittest-discover-952149f.log
Criteria:
- R-01: pass - every graft.py analysis helper surfaces status+error: _cmd_status maps `[graft error]` (missing binary/install) to 'unavailable', other nonzero exits to 'error' (.agentsflower/tools/graft.py:155-162); graft_impact additionally distinguishes 'empty' (parsed, no matches/affected_files/files) from 'error' incl. exit-0 non-JSON output (graft.py:228-255); graft_build/query/symbols return ok|error|unavailable (graft.py:176-272); graft_blast_radius_detailed marks the aggregate 'unavailable'/'error' if any target degrades (graft.py:274-326). No path reports failure as healthy-empty: failure statuses are never in ok/empty, `ok` is `status in ("ok","empty")`. Note: `[graft execution error]` (spawn/timeout) classifies as 'error' not 'unavailable' per the docstring's scoping - still honest, never empty.
- R-02: pass - graft_blast_radius returns graft_blast_radius_detailed(...)["files"], keeping list[str] ([] on any failure) for gate.py (graft.py:329-341); gate.py:366-376 calls it with documented degrade-to-literal-overlap semantics. compute_conversation_blast_radius consumes graft_blast_radius_detailed (studio.py:631); grep shows no other list-helper callers besides gate.py; mcp_server.py and /api/graft/* pass result dicts through, so added fields are additive-compatible.
- R-03: pass - blast payload: engine is 'graft-ast' iff graft_status in (ok,empty) else 'heuristic-fallback', plus graft_status/graft_error/fallback_files fields (studio.py:622-672); synthesize summary reads 'heuristic fallback blast radius (graft: <status>)' instead of claiming AST (studio.py:1097-1104); missing helper or module -> 'unavailable' with error text; exceptions during the probe -> 'error' with message. Endpoint shape otherwise unchanged (additive keys; studio.js:2678 only reads affected_files).
- R-04: pass - discriminating proven empirically: ran the 9 new GraftStatusTests and the 5 new studio tests against parent-commit graft.py/studio.py in a temp mirror; all 9 graft cases fail (KeyError 'status'/assertions) and all 5 studio cases fail (AttributeError graft_blast_radius_detailed, KeyError graft_status/fallback_files) . Nonzero error-vs-empty, unavailable, non-JSON and mixed-aggregation cases all execute. `git show --stat 952149f` lists only the four Allowed files (graft.py, studio.py, test_graft.py, test_studio.py); `git diff --check 952149f^ 952149f` clean; suite clean at 952149f per the check above - evidence: .agentsflower/tasks/.runtime/T-443.evidence/T-443.prechange-discrimination.log
New defects (outside the task):
- Carried forward from T-260's Result (outside its Allowed files): .agentsflower/studio/studio.js still shows a static 'Graft local blast-radius active' caption; the backend payload now labels fallback but the caption text itself was not changed.
- Task File header says Worktree: worktrees/t-443-review-t260, but the launcher actually gave a detached-HEAD review checkout named worktrees/t-260-graft-analysis-status.t-443 at exactly the Verifies SHA; treated as the intended disposable review checkout (same pattern exists for .t-442).
Cannot verify, needs:
- nothing
Proposed memory updates:
- Support T-260's proposal: decisions.md could record the graft result contract (all graft.py analysis helpers report status ok|empty|error|unavailable + error; blast consumers use graft_blast_radius_detailed; bare graft_blast_radius is gate.py's intentional degrade-only list helper).
