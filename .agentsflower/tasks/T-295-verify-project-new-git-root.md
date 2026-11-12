# T-295: Verify project new git root (functional tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Verifies: T-242 @ d82cfe02cc4c5372315792a66a78e43e0a21406a
Independent check: none - independent verifier

## Goal

Independently verify T-242's artifact at the exact SHA
`d82cfe02cc4c5372315792a66a78e43e0a21406a` in a fresh detached checkout
and session. T-242 fixed `cli.py cmd_project` (F05b): `project new`
inside a foreign git work tree must not silently adopt the parent repo -
it refuses with the parent root named and an explicit opt-in, or follows
the documented standalone path.

Procedure, fixed: (1) in the checkout's temp area, `git init` a PARENT
repo, then run `cli.py project new <parent>/child` (or the agentsflower
entry it maps to) -> non-zero exit, message naming the parent root and
the `--inside-repo` opt-in, installer NOT invoked (verify no child
`.agentsflower/` appeared); (2) repeat WITH the explicit opt-in flag ->
install proceeds deliberately; (3) `project new` in a dir outside any
work tree -> standalone behavior unchanged; (4) inside the target's OWN
repo -> unchanged; (5) mutation: remove the rev-parse guard and confirm
the new tests FAIL; (6) baseline at the parent commit shows silent
adoption; (7) run the Checks.

## Acceptance criteria

- [ ] V-01: Foreign-work-tree `project new` refuses: non-zero, names
  the parent root + opt-in, installer not invoked (no `.agentsflower/`
  created).
- [ ] V-02: Explicit `--inside-repo` opt-in installs deliberately
  inside the parent.
- [ ] V-03: Outside any work tree and inside the target's own repo,
  behavior unchanged.
- [ ] V-04: `python -m unittest discover -s .agentsflower/tests -p
  "test_cli.py"` passes; regression cases execute.
- [ ] V-05: Mutation check - dropping the guard makes the new tests
  FAIL; restore and confirm green.
- [ ] V-06: Pre-fix baseline - at the parent commit the same fixture
  silently adopts the parent (the defect); before/after evidence.
- [ ] V-07: `git diff --check` clean; the known environmental
  test_install.py failure is not a defect of this artifact.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_cli.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_cli.py"` -> pass (20 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> fail (698 passed / 1 failed, 6 skipped; 705 ran);
  the sole failure is the known environmental test_install.test_git_init_dry_run_creates_nothing
- `git diff --check` -> pass (clean; also clean over 787f042..d82cfe0)
Criteria:
- V-01: pass - evidence: .agentsflower/tasks/.runtime/T-295.evidence/v01-refusal.txt - real-git fixture:
  git-init'd parent in the checkout temp area, `cli.py project new <parent>/child` exited 1, message names
  the parent root E:/Projects/AgentFlow/worktrees/t-242-project-new-git-root.t-295/.t295tmp/parent and the
  `agentsflower project new <path> --inside-repo` opt-in; installer NOT invoked (no child/.agentsflower -
  only the empty target dir that cmd_project mkdirs before probing remains)
- V-02: pass - evidence: .agentsflower/tasks/.runtime/T-295.evidence/v02-optin.txt - same fixture with
  `--inside-repo`: exit 0, installer ran deliberately (127 actions, child/.agentsflower created,
  initial commit landed inside the parent repo) - the documented nested opt-in path
- V-03: pass - evidence: .agentsflower/tasks/.runtime/T-295.evidence/v03-outside.txt,
  .agentsflower/tasks/.runtime/T-295.evidence/v03-ownrepo.txt,
  .agentsflower/tasks/.runtime/T-295.evidence/v06-baseline-outside.txt - outside any work tree the new
  guard does not fire and the installer is invoked exactly as at base (identical "STOP: not a git work
  tree", exit 1, at d82cfe0 and at 787f042); inside the target's own repo (top == target) the standalone
  install proceeds unchanged, exit 0, "Successfully scaffolded"
- V-04: pass - evidence: .agentsflower/tasks/.runtime/T-295.evidence/v04-test_cli.txt - 20 tests OK;
  ProjectNewTests executes the regression cases (foreign-tree refusal, opt-in pass-through,
  outside-worktree install, own-repo-root install, unchanged attach/update)
- V-05: pass - evidence: .agentsflower/tasks/.runtime/T-295.evidence/v05-mutated.txt,
  .agentsflower/tasks/.runtime/T-295.evidence/v05-restored.txt - removing the `if not inside_repo:`
  probe block makes test_new_inside_foreign_work_tree_refuses FAIL (20 ran, 1 failure, installer mock
  invoked where it must not be); restored via git checkout -> 20/20 OK, cli.py clean
- V-06: pass - evidence: .agentsflower/tasks/.runtime/T-295.evidence/v06-baseline.txt - same fixture on
  a git-archive export of parent commit 787f042 (whose cli.py has no git_toplevel guard): exit 0,
  child/.agentsflower created AND committed inside the parent repo (parent log: 4ced68e "chore:
  initialize AgentsFlower") - the silent adoption this fix removes
- V-07: pass - evidence: .agentsflower/tasks/.runtime/T-295.evidence/v07-fullsuite-full.txt - `git diff
  --check` clean verbatim and over the artifact range; the single suite failure is
  test_git_init_dry_run_creates_nothing, which fails identically on the baseline export's test_install.py
  (23 ran, 1 failure): environmental (%TEMP% resolves inside the C:/Users/Win10Pro git work tree, so the
  dry-run plan omits the git-commit action), not a defect of this artifact - install.py untouched by the diff
New defects (outside the task):
- none observed; on refusal the command leaves the empty target directory it mkdir'd before probing -
  cosmetic, consistent with the message text
Cannot verify, needs:
- nothing
Proposed memory updates:
- none; the developer's known-issues proposal (test_install fixture isolation for %TEMP% inside a home
  work tree) is confirmed by the identical baseline failure
