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
