# T-454: Review integrated-check Setup links (review tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-446
Independent check: none
Branch: t-454-review-t446
Worktree: E:/Projects/AgentFlow/worktrees/t-454-review-t446
Resume: none
Verifies: T-446 @ 510c07b6e969049e58cb7c639971a2263f2b3b98

## Goal

Independently review T-446 artifact 510c07b6e969049e58cb7c639971a2263f2b3b98 by
checklist in a disposable checkout: (1) `git show 510c07b6e969049e58cb7c639971a2263f2b3b98`
- every `## Setup: - link:` entry is materialized as a junction/symlink inside each
detached trial tree after checkout and before the Checks run, mirroring
run_task.py `make_link` semantics (mklink /J on Windows, symlink elsewhere);
(2) each created junction is removed in a finally BEFORE the trial worktree is
removed, reparse-point-aware (rmdir/unlink, never followed), on both the
integrated_problems and base_failing paths; (3) tasks without link setups take the
unchanged code path; (4) the new tests are discriminating (fail pre-fix, pass at
the artifact); (5) run the task's Checks in the checkout and record results.

## Read first

- `.agentsflower/tasks/T-446-integrated-check-setup-links.md` (contract under test, Result at 510c07b6e969049e58cb7c639971a2263f2b3b98)
- `.agentsflower/tools/gate.py` (`detached_trees`, `integrated_problems`, `base_failing`)
- `.agentsflower/tools/run_task.py` (`make_link`, `remove_link` semantics to mirror)
- `.agentsflower/tests/test_gate.py` (`IntegratedSetupLinkTests`, `task_text` `setup` parameter)

## Allowed files

- `.agentsflower/tasks/.runtime/T-454.evidence/` (evidence output only; name files `T-454.*`)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_gate.py"` (in a checkout of 510c07b6e969049e58cb7c639971a2263f2b3b98)

## Acceptance criteria

- R-01: [review] both trial-tree call sites (`integrated_problems` trial-merge tree and `base_failing` comparison tree) pass the task's link setups into `detached_trees`, which materializes each `- link:` entry after checkout and before `run_checks`; junction/symlink creation matches run_task.py `make_link` semantics
- R-02: [review] every created junction is unlinked in a finally before `git worktree remove`/`shutil` cleanup, reparse-point-aware and never followed, on success and error paths; a junction whose target vanished mid-check cannot propagate a secondary failure that hides the verdict
- R-03: [review] the new `IntegratedSetupLinkTests` are discriminating: they fail on the pre-fix gate and pass at 510c07b6e969049e58cb7c639971a2263f2b3b98, covering L-01 visibility and L-02 target integrity on passing and failing paths
- R-04: [review] only the two Allowed files changed; `integrated_problems` signature is unchanged (accept.py unaffected); tasks without `- link:` entries take the previous code path; suite clean at 510c07b6e969049e58cb7c639971a2263f2b3b98 modulo the documented ambient TZ flake

## Result

<!-- Result lines: keep `evidence:` last on a line, only claimed paths after it;
     every claimed path must sit inside `.agentsflower/tasks/.runtime/T-454.evidence/`
     and be named `T-454.*`. Never put bare `N/N` tokens on an `evidence:` line. -->
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_gate.py"` -> pass (10 passed / 0 failed, run in the detached checkout of the Verifies commit)
Criteria:
- R-01: pass - both trial-tree call sites pass the task's link setups into detached_trees: integrated_problems (gate.py, `detached_trees(refs, setup_links(t))`) and base_failing (same call). Materialization runs after every `git worktree add --detach` and before `yield`/`run_checks`; each `- link:` entry lands at Path(tmp)/rel pointing at ROOT/rel. gate.make_link is a verbatim mirror of run_task.make_link - identical COMSPEC `mklink /J` command + list2cmdline on Windows, os.symlink elsewhere; only the exception type differs (TaskError vs LaunchError). The dst.exists()/is_symlink() skip plus parent mkdir mirrors init_workdir placement, so for a workspace the repo-prefixed setup path lands inside that repo's trial tree. evidence: .agentsflower/tasks/.runtime/T-454.evidence/T-454.artifact-links-tests.log
- R-02: pass - the finally in detached_trees runs `remove_link` for every entry of `linked` before the `git worktree remove --force` loop, on success and error paths, shared by integrated_problems and base_failing. remove_link lstat's the path, requires is_symlink or FILE_ATTRIBUTE_REPARSE_POINT, then unlink/rmdir - never followed; a junction whose target vanished mid-check is still lstat-able and rmdir removes the reparse point without needing the target, so no secondary failure hides the verdict; a vanished junction is an OSError skip. Only self-created links are unlinked (paths skipped by the exists/is_symlink guard are never appended). Both new tests assert the main-folder dep/assets/marker.txt intact after real passing and failing `gate.py done` runs. evidence: .agentsflower/tasks/.runtime/T-454.evidence/T-454.artifact-links-tests.log
- R-03: pass - at the artifact IntegratedSetupLinkTests ran 2 passed / 0 failed. On the pre-fix gate (gate.py from `git show 510c07b^` planted in a scratch copy, same test file) the suite FAILED, failures=1: test_link_setup_is_visible_to_the_integrated_check fails with the reported defect exactly (worktree check exit 0 vs integrated run exit 1, tagged pre-existing). Reading note: test_link_target_survives_a_failing_check passes pre-fix vacuously - unfixed code never creates a junction, so the L-02 hazard cannot manifest; post-fix it exercises base_failing's link path and would catch any cleanup that follows the junction (marker.txt asserted intact). I read "they fail on the pre-fix gate" at the suite level: the IntegratedSetupLinkTests run does fail pre-fix. evidence: .agentsflower/tasks/.runtime/T-454.evidence/T-454.prefix-gate-test_gate.log
- R-04: pass - `git show --stat` lists only .agentsflower/tools/gate.py and .agentsflower/tests/test_gate.py (the two Allowed files); `git show 510c07b --check` clean. integrated_problems(t, shas, log) signature unchanged and accept.py untouched; detached_trees' new `links=()` default plus setup_links(t)==[] for tasks without `- link:` entries reproduce the previous code path (the 8 pre-existing test_gate tests all pass). Full suite at the artifact: 948 tests ran, 1 failure, 6 skipped - the sole failure is test_dashboard.test_demo_task_fields_match_pre_roadmap_build, the documented ambient TZ fixture flake (known-issues 2026-12-05: createdAt +02:00 vs +03:00, same instant, fails identically on baseline). evidence: .agentsflower/tasks/.runtime/T-454.evidence/T-454.full-suite.log
New defects (outside the task):
- none found by this review. T-446's own "Found, not fixed" residual stands: `Setup - copy:` entries are still not materialized in detached trial trees (outside the L-01/L-02 contract).
Cannot verify, needs:
- nothing - all checks ran in the disposable checkout.
Proposed memory updates:
- none.
