# T-260: Graft analysis status honesty (F12c)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-259
Independent check: tester
Branch: t-260-graft-analysis-status
Worktree: E:/Projects/AgentFlow/worktrees/t-260-graft-analysis-status
Resume: none

## Goal

Graft consumers must distinguish 'graph unavailable/error' from 'genuinely empty result': a missing or failing graft graph must not be reported as an empty blast radius/analysis. Fallback output must be labelled as such.

## Read first

- `.agentsflower/tools/graft.py` (error/empty return shapes)
- `.agentsflower/tools/studio.py` (graft consumer display)
- `.agentsflower/tests/test_graft.py`, `test_studio.py`

## Allowed files

- `.agentsflower/tools/graft.py`
- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_graft.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] S-01: Missing/erroring graft produces a distinct unavailable/error status, never an
  empty-but-healthy result.
- [ ] S-02: A genuinely empty analysis still reports empty correctly.
- [ ] S-03: Studio fallback display is labelled as fallback/unavailable.
- [ ] S-04: Regression coverage executes nonzero error-vs-empty cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: 952149f on t-260-graft-analysis-status
Files:
- .agentsflower/tools/graft.py - new _cmd_status/_impact_data_empty; graft_build/query/symbols/impact now return status (ok|empty|error|unavailable) + error field; new graft_blast_radius_detailed aggregates status/files/errors; graft_blast_radius keeps the list contract for gate.py
- .agentsflower/tools/studio.py - compute_conversation_blast_radius consumes graft_blast_radius_detailed: engine is 'graft-ast' only on ok/empty, else 'heuristic-fallback'; result gains graft_status, graft_error, fallback_files (injected defaults labelled); synthesize summary names the heuristic fallback with the graft status
- .agentsflower/tests/test_graft.py - new GraftStatusTests: 9 cases covering empty-vs-nonzero-vs-unavailable-vs-non-JSON for impact/query/symbols and detailed blast incl. list-compat
- .agentsflower/tests/test_studio.py - 4 existing graft mocks moved to graft_blast_radius_detailed; 5 new tests for unavailable/error labelling, healthy empty, fallback_files label, and the synthesize fallback summary
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (942 passed / 0 failed, 6 skipped)
- `git diff --check` -> pass
Criteria:
- S-01: pass - missing/erroring graft yields status 'unavailable' or 'error' plus error text, never 'empty': .agentsflower/tools/graft.py (_cmd_status, graft_impact, graft_blast_radius_detailed); proven by test_impact_missing_binary_is_unavailable, test_impact_nonzero_is_error_not_empty, test_blast_detailed_* in .agentsflower/tests/test_graft.py
- S-02: pass - a genuinely empty analysis still reports status 'empty' with ok=True: test_impact_empty_is_healthy_empty, test_blast_detailed_empty_and_compat_list in .agentsflower/tests/test_graft.py; engine stays 'graft-ast' per test_blast_radius_healthy_empty_keeps_graft_engine in .agentsflower/tests/test_studio.py
- S-03: pass - Studio blast payload labels fallback via engine 'heuristic-fallback', graft_status/graft_error fields, fallback_files list, and the synthesize summary 'heuristic fallback blast radius (graft: <status>)': .agentsflower/tools/studio.py; proven by test_synthesize_labels_graft_unavailable_fallback, test_blast_radius_* tests in .agentsflower/tests/test_studio.py
- S-04: pass - GraftStatusTests executes nonzero error-vs-empty, unavailable, non-JSON and mixed aggregation cases (.agentsflower/tests/test_graft.py); studio label cases in .agentsflower/tests/test_studio.py
Found, not fixed:
- .agentsflower/studio/studio.js (outside Allowed files) still prints a static 'Graft local blast-radius active' caption and renderGraftOutput only shows res.output/res.error; the backend payloads now carry status/error so impact failures surface via res.error instead of 'no direct matches', but the static caption text itself was not touched.
- Pre-change suite run showed one flake: TestOriginEnforcement.test_post_null_origin_refused erred once with WinError 10053 (connection aborted), passed standalone and in the final green suite.
Proposed memory updates:
- decisions.md could note the graft result contract: all graft.py analysis helpers report status ok|empty|error|unavailable; consumers of blast radius use graft_blast_radius_detailed, the bare graft_blast_radius list helper is for gate.py's intentional degrade-only use.
