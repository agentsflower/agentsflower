# T-446: Integrated check must apply Setup links in trial-merge trees

Role: developer
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Effort: high
Depends on: none
Independent check: tester
Branch: t-446-integrated-check-setup-links
Worktree: E:/Projects/AgentFlow/worktrees/t-446-integrated-check-setup-links

## Goal

Bug found in installed project (NotebookLM extension, 2026-11-29): `detached_trees()` in tools/gate.py checks out trial-merge trees but never applies `## Setup: - link:` junctions. For Node projects `frontend/node_modules` is absent in the trial tree, so `npm test` fails with 'vitest is not recognized' and NO JS task can ever pass accept.py's integrated check. Template defect, unrelated to product code.

## Required behavior

In `integrated_problems` (or detached_trees), after checkout and before run_checks: for each `Setup: - link:` entry create the junction (mirror run_task.py make_link logic, cmd mklink /J on Windows, symlink elsewhere); remove the junction in a finally BEFORE the worktree is removed — git worktree remove follows junctions and would delete the main folder target contents (the exact 2.11.4 hazard). Local patch reference implementation exists in the NotebookLM project install (code_3/.agentsflower/tools/gate.py, integrated_problems). Add regression coverage: a task with a link setup passes integrated check with the linked resource visible; main-folder target intact after cleanup. CHANGELOG entry + version bump + decisions entry per template rules; migration notes for installed projects.

## Evidence

Reproduction: any Node workspace project task with `## Checks: npm --prefix frontend test -- --run` and `## Setup: - link: frontend/node_modules` — accept.py stops at 'the integrated result does not pass the task Checks' with vitest-not-recognized in the accept log.

## Read first

- `.agentsflower/tools/gate.py` (`detached_trees`, `integrated_problems`, the checks runner)
- `.agentsflower/tools/run_task.py` (`make_link` junction creation/removal logic to mirror)
- `.agentsflower/tests/test_gate.py` (existing integrated-check coverage and fixture style)

## Allowed files

- `.agentsflower/tools/gate.py`
- `.agentsflower/tests/test_gate.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.
- `CHANGELOG.md`, `.agentsflower/VERSION`, `.agentsflower/state/decisions.md` - Stage-10 release bookkeeping is centralized in T-376; instead, the Result must describe the behavior change and the migration impact for installed projects precisely enough for that sweep.

## Acceptance criteria

- [ ] L-01: In the integrated check, every `## Setup: - link:` entry of the task is materialized as a junction/symlink inside each trial-merge tree after checkout and before the task's Checks run, so a check command can observe the linked resource inside the tree.
- [ ] L-02: Each such junction is removed in a finally BEFORE the trial worktree is removed, and the main-folder link target's contents are intact after cleanup - no follow-through deletion (the 2.11.4 hazard).
- [ ] L-03: Discriminating regression coverage in `test_gate.py`: fails on the unfixed behavior (no junction materialized in the trial tree), passes after the fix, and covers both L-01 visibility and L-02 target integrity.
- [ ] L-04: Tasks without link setups are unaffected: no behavior change in the integrated check for them (full unittest suite shows no new failures beyond pre-existing ambient flakes, which must be identified as such on the unfixed baseline).

## Checks

- `python -m unittest discover -s .agentsflower/tests` - L-01, L-02, L-03, L-04
- `git diff --check` - hygiene

## Result
Outcome: completed
Change: 510c07b6e969049e58cb7c639971a2263f2b3b98 on t-446-integrated-check-setup-links
Files:
- .agentsflower/tools/gate.py - detached_trees(refs, links=()) materializes each `Setup - link:` entry as a junction (mklink /J on Windows) or symlink (elsewhere) inside the temp trial tree after checkout, and unlinks it in the finally BEFORE `git worktree remove` runs; make_link/remove_link mirror run_task.py (reparse-point check, rmdir/unlink, never follow-through). Both callers - integrated_problems (trial-merge trees) and base_failing (current-base trees) - pass setup_links(t), so the integrated result and the pre-existing-failure comparison observe the same linked resources.
- .agentsflower/tests/test_gate.py - new IntegratedSetupLinkTests plus a `setup` parameter on the task_text fixture: a task declaring `- link: dep/assets` whose uncommitted target exists only in the main folder (gitignored, node_modules shape) exercises `gate.py done` end to end.
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (948 run / 1 fail / 6 skipped; the one failure is test_dashboard.test_demo_task_fields_match_pre_roadmap_build, the documented ambient TZ fixture flake - identical on the unfixed baseline run, 946/1/6)
- `git diff --check` -> pass
Criteria:
- L-01: pass - detached_trees creates a junction/symlink per `Setup - link:` after worktree checkout and before run_checks; the regression check command observes dep/assets/marker.txt inside the trial-merge tree and `gate.py done` returns 0. evidence: .agentsflower/tools/gate.py, .agentsflower/tests/test_gate.py
- L-02: pass - the finally unlinks each created junction (reparse-point-aware rmdir/unlink, never followed) before `git worktree remove --force`; the main-folder target's contents are asserted intact after both a passing and a failing done run, including the base_failing error path. evidence: .agentsflower/tools/gate.py, .agentsflower/tests/test_gate.py
- L-03: pass - IntegratedSetupLinkTests fails on the unfixed gate (`check failed on the integrated result (exit 1)`, worktree run exit 0 vs integrated run exit 1) and passes after the fix; covers L-01 visibility and L-02 target integrity. evidence: .agentsflower/tests/test_gate.py
- L-04: pass - the fixed-code suite shows no new failures beyond the ambient flake that fails identically on the unfixed baseline (test_dashboard TZ fixture, documented in known-issues 2026-12-05); tasks without link setups are unaffected - links=() defaults to the previous code path. evidence: .agentsflower/tests/test_gate.py
Found, not fixed:
- `Setup - copy:` entries are still not materialized in detached trial trees (same class of gap as the reported link defect, but outside the L-01/L-02 contract): a task whose Checks need a copied resource would fail the integrated check the same way.
- test_dashboard.test_demo_task_fields_match_pre_roadmap_build ambient TZ flake already documented in state/known-issues.md (2026-12-05); reproduced here on both runs.
Proposed memory updates:
- CHANGELOG/VERSION/decisions (T-376 sweep): fixed - gate.py's integrated check (accept.py + `gate.py done`) now applies every `## Setup: - link:` entry inside the trial-merge and base comparison trees, so Node/workspace tasks whose Checks need the linked resource (e.g. node_modules) can pass; junctions are unlinked before each temporary worktree is removed, preserving the 2.11.4 no-follow-through guarantee. Migration for installed projects: replace `.agentsflower/tools/gate.py` with this template version; no protocol, role, Task File or state changes needed - tasks with `Setup - link:` simply stop failing the integrated check spuriously.
