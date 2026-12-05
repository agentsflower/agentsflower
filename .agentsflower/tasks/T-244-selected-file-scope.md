# T-244: Selected product file scope (F06b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-243
Independent check: tester
Branch: t-244-selected-file-scope
Worktree: E:/Projects/AgentFlow/worktrees/t-244-selected-file-scope
Resume: none

## Goal

`synthesize_tasks_from_chat` must scope generated tasks to the user-selected product files: unknown/unselected files must not be silently replaced with default tools/studio.py/test paths. When the mapping is uncertain the task must say so explicitly instead of asserting bogus Allowed files.

## Read first

- `.agentsflower/tools/studio.py` (`synthesize_tasks_from_chat` file-scoping branch)
- `.agentsflower/tests/test_studio.py`

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] S-01: Generated Allowed files reflect the selected product files; no silent fallback
  to tools/studio.py/test_studio.py for unrelated selections.
- [ ] S-02: Unresolvable file selections surface an explicit uncertainty marker.
- [ ] S-03: Well-known selections keep current correct mapping.
- [ ] S-04: Regression coverage executes nonzero selection cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: 8b51005611575b8a4272156d3963ee00793e3e5e on t-244-selected-file-scope
Files:
- .agentsflower/tools/studio.py - compute_conversation_blast_radius reports file-like tokens that match nothing as `unresolved` and no longer seeds graft with a default studio.py probe when nothing was targeted; synthesize_tasks_from_chat computes the discussion blast without default injection, keeps unresolvable selections literally in Allowed files, and flags the contract with `scope_uncertain`, `unresolved_files` and an explicit `File scope UNCERTAIN` criterion instead of fabricating studio.py/test_studio.py paths; attempt 2 fixes: unresolved tokens are tracked in `unresolved_seen` across the accumulated blast so EVERY generated task carrying an unresolvable literal (including companion "Add unit tests" tasks that inherit it via fallback) gets the marker trio, and a request with no discussion (synthetic demo fixture) marks all generated tasks scope_uncertain with a "no discussion supplied" criterion detail
- .agentsflower/tests/test_studio.py - added test_synthesize_scopes_allowed_files_to_selected_product_files, test_synthesize_unresolvable_selection_keeps_literal_and_marks_uncertainty, test_synthesize_unscoped_selection_does_not_fabricate_default_paths, test_synthesize_companion_task_carries_uncertainty_marker, test_synthesize_empty_body_marks_synthetic_scope_uncertain
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (870 passed / 0 failed, 6 skipped)
- `git diff --check` -> pass
Criteria:
- S-01: pass - resolved selections land verbatim in allowed_files (e.g. gate.py -> .agentsflower/tools/gate.py) while unresolvable or absent selections never fall back to .agentsflower/tools/studio.py/.agentsflower/tests/test_studio.py; both default-injection paths (blast fallback and the studio.py graft probe seed) are removed in .agentsflower/tools/studio.py and asserted by the negative tests in .agentsflower/tests/test_studio.py
- S-02: pass - unresolvable selections surface three explicit markers on every generated task carrying them: `scope_uncertain: true`, `unresolved_files` listing the tokens, and a `C-NN: File scope UNCERTAIN (...) confirm Allowed files before dispatch` criterion; the `f not in item_files` mask that let companion tasks drop the marker is replaced by `unresolved_seen` set-membership, so an inherited literal is flagged too (T-413 finding 1, asserted by test_synthesize_companion_task_carries_uncertainty_marker); empty-body requests mark all tasks uncertain via `synthetic_discussion` with a "no discussion supplied - synthesized demo scope" detail (T-413 finding 2, asserted by test_synthesize_empty_body_marks_synthetic_scope_uncertain)
- S-03: pass - well-known selections keep the existing mapping: existing-file, basename-index, known-artifact and loose frontend-extension resolution are untouched, verified by test_synthesize_scopes_allowed_files_to_selected_product_files plus all pre-existing synthesize tests still passing
- S-04: pass - five cases execute real endpoint synthesis: resolved selection, unresolvable token, unscoped discussion, single-item discussion whose generated companion task must carry the marker, and the empty-body degenerate request; both new attempt-2 cases failed on the attempt-1 code (companion scope_uncertain=false, empty-body confident studio.py scope) and pass now
Found, not fixed:
- none observed
Proposed memory updates:
- none

## Tester findings to address (T-413 partial, attempt 2)

T-413's independent endpoint drives found two residual gaps:

1. Companion "Add unit tests and gate verification" tasks inherit an
   unresolvable literal in allowed_files with scope_uncertain=false,
   unresolved_files=[] and no UNCERTAIN criterion - the `f not in
   item_files` filter masks the re-detected token once it sits in the
   accumulated blast. The marker trio must apply to EVERY generated task
   carrying an unresolvable file token (S-02 says "per task").
   Repro: POST /api/task/synthesize with a single-item discussion
   mentioning web/billing_daemon.py -> tasks[1] companion.

2. Empty-body POST /api/task/synthesize still yields confident
   studio.py/test_studio.py Allowed files via the canned default
   discussion (pre-existing since T-136). If this is intentionally a demo
   fixture outside the selection path, bound the scope claim in the
   Result and disclose it under Found-not-fixed; otherwise mark the
   generated tasks scope_uncertain like the unscoped case.

Full evidence: .agentsflower/tasks/.runtime/T-413.evidence/T-413.synthesize_responses.json
