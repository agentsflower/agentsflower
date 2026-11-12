# T-296: Review project new git root (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Verifies: T-242 @ d82cfe02cc4c5372315792a66a78e43e0a21406a
Independent check: none - independent reviewer

## Goal

Independent code review of T-242's artifact at the exact SHA
`d82cfe02cc4c5372315792a66a78e43e0a21406a` in a fresh detached checkout.
This is REVIEW, not functional testing: read the diff closely and judge
scope fidelity, regression coverage quality, and hidden behavior.
Report findings; do not modify anything.

## Acceptance criteria

- [ ] R-01: Scope fidelity - every changed file inside the Allowed
  list (cli.py + test_cli.py + GUIDE docs); nothing else changed.
- [ ] R-02: No weakened or deleted tests; new coverage executes the
  refusal/opt-in/standalone cases for real.
- [ ] R-03: The guard logic is sound: `rev-parse --show-toplevel`
  comparison handles the same-repo target correctly, a missing/gitless
  target doesn't crash, and the refusal message names the parent root
  plus opt-in.
- [ ] R-04: attach/update/list and other subcommands untouched in
  behavior; no flag parsing regressions (opt-in after path handled).
- [ ] R-05: No hidden behavior: no unrelated edits, no debug leftovers,
  no commented-out logic, no new subprocess paths without bounds.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_cli.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_cli.py"` -> pass (20 passed / 0 failed)
- `git diff --check` -> pass (clean; diff-scoped `git diff HEAD~1 HEAD --check` also clean)
Criteria:
- R-01: pass - - - - - evidence: .agentsflower/tasks/.runtime/T-296.evidence
  branch-commits.txt. HEAD is a single commit over merge-base 787f042 touching exactly
  .agentsflower/tools/cli.py, .agentsflower/tests/test_cli.py, GUIDE.md, GUIDE.ru.md -
  all inside the Allowed list; numstat shows additions only (70/14/3/3, zero deletions).
- R-02: pass - - - test-cli-run.txt. test_cli.py diff is - - evidence: .agentsflower/tasks/.runtime/T-296.evidence
  purely additive (two imports + ProjectNewTests); no existing test touched. The five
  new tests drive real cli.main() calls - parsing, mkdir, branching all execute; only
  the subprocess boundary is mocked. Refusal test asserts nonzero exit, parent root and
  --inside-repo in stderr, and installer argv never sent.
- R-03: pass - - - real-ownroot-run.txt, - - evidence: .agentsflower/tasks/.runtime/T-296.evidence
  real-gitless-run.txt. Real-git runs: nested target -> exit 1, message names the
  resolved parent root and the --inside-repo opt-in, installer not invoked; own repo
  root -> top==target, standalone install runs to completion (exit 0); gitless target
  -> probe rc 128, no crash, installer's own pre-existing STOP applies. git_toplevel
  mirrors install.py's git() helper argv-for-argv; Path normcase makes the top==target
  comparison case-insensitive on Windows; mkdir precedes the probe so a missing target
  cannot break `git -C`.
- R-04: pass - - - Only the `new`/`create` branch changed - - evidence: .agentsflower/tasks/.runtime/T-296.evidence
  attach/update/list lines are untouched context. `--inside-repo` is read only after
  the path (rest[1:]); a flag in first position is still treated as the path exactly
  as before, so no parsing regression. test_attach_and_update_unchanged verifies the
  update argv keeps `--update --inside-repo` and runs no probe.
- R-05: pass - - - worktree-status.txt (review checkout - - evidence: .agentsflower/tasks/.runtime/T-296.evidence
  clean). No unrelated edits, no debug prints, no commented-out logic. The new
  subprocess is a fixed argv list without shell, same shape as the pinned install.py
  helper; user input reaches it only via `git -C <target>`.
New defects (outside the task):
- none found. Observations, not defects: a refused `project new` leaves the just-created
  empty target dir behind (mkdir must precede `git -C`); the probe has no timeout and
  would FileNotFoundError on a missing git binary - identical exposure to the pinned
  install.py helper the contract required.
Cannot verify, needs:
- nothing; all criteria checked on this machine (Windows, real git).
Corroboration of the checked task's disclosure:
- Full suite independently re-run at this SHA: 705 tests, 1 failure, 6 skipped -
  the failure is test_install.InstallTests.test_git_init_dry_run_creates_nothing,
  the disclosed pre-existing environmental one (%TEMP% resolves the C:/Users/Win10Pro
  work-tree HEAD); evidence: full-suite.txt. install.py/test_install.py are untouched
  by the commit.
Proposed memory updates:
- known-issues.md: corroborated T-242's disclosure - test_git_init_dry_run_creates_nothing
  fails on machines where the user's home folder is a git work tree; fix is fixture
  isolation in test_install.py, recheck under a scoped test-isolation task.
