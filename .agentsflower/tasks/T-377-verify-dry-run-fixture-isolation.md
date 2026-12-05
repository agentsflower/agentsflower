# T-T-377: Verify dry-run fixture isolation (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-369 @ 83648cf93ca8ce1242992c227f896c4798220bc7
Independent check: none - independent verifier

## Goal

Independently verify T-369's artifact at the exact SHA
`83648cf93ca8ce1242992c227f896c4798220bc7` in a fresh detached
checkout and session. T-369 repaired the deterministic
`test_git_init_dry_run_creates_nothing` failure by isolating the
test's scratch target from enclosing repositories: the scratch
dir is built under `Path(self.tmp.name).resolve()` (matching the
form the setUp `GIT_CEILING_DIRECTORIES` pin uses), ambient
`GIT_*` pointer vars are scrubbed during the install call, and
`test_git_init_does_not_reinitialize_an_existing_repo` now also
asserts the dry-run `--git-init` plan omits init/commit on a
real repository.

Procedure, fixed: (1) read the diff and Result - it must touch
ONLY test_install.py (install.py byte-unchanged); (2) run
test_install.py - the previously-failing test must pass on THIS
host (whose %TEMP% sits inside a git worktree); (3) independently
demonstrate the isolation: under a scratch child of %TEMP%,
`git rev-parse --show-toplevel` must fail (128) WITH the test's
ceiling set and must find `C:/Users/Win10Pro` WITHOUT it;
(4) verify the `GIT_*` scrub names the dangerous pointer vars
(GIT_DIR, GIT_WORK_TREE et al.) while keeping
GIT_CEILING_DIRECTORIES; (5) confirm the extended existing-repo
test asserts a dry-run plan without init/commit actions.
## Acceptance criteria

- [ ] V-01: `test_git_init_dry_run_creates_nothing` passes on
  this host at the artifact SHA; the enclosing-repo failure mode
  is provably blocked.
- [ ] V-02: The ceiling/env mechanism is demonstrated
  independently (rev-parse 128 with ceiling, finds enclosing
  repo without; GIT_* scrub present).
- [ ] V-03: `test_git_init_does_not_reinitialize_an_existing_repo`
  now asserts the dry-run plan has no init/commit actions on a
  real repo.
- [ ] V-04: install.py unchanged; all test_install.py tests
  green.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"` -> pass (29 passed / 0 failed, 24.6s, at 83648cf detached)
- `git diff --check` -> pass (exit 0, clean detached checkout; `git diff --check 83648cf^ 83648cf` on the artifact itself also clean)
Criteria:
- V-01: pass - `test_git_init_dry_run_creates_nothing` passes on this host at 83648cf93ca8ce1242992c227f896c4798220bc7 (detached, clean tree): 29/29 in the verbatim suite and 1/1 standalone (0.172s). The enclosing-repo failure mode is provably blocked: on this host `git rev-parse --verify HEAD` under a scratch child of %TEMP% returns the enclosing repo's HEAD without the fixture's controls, while the fixture's `GIT_CEILING_DIRECTORIES` (resolved temp root) makes the same probe return 128 and the `GIT_*` scrub removes the pointer bypass (see V-02). evidence: .agentsflower/tasks/.runtime/T-377.evidence/T-377.checks.txt, .agentsflower/tasks/.runtime/T-377.evidence/T-377.single-tests.txt, .agentsflower/tasks/.runtime/T-377.evidence/T-377.isolation-demo.txt
- V-02: pass - independently demonstrated under a fresh scratch child of `C:\Users\Win10Pro\AppData\Local\Temp`: `git rev-parse --show-toplevel` finds `C:/Users/Win10Pro` (rc=0) without the ceiling and fails rc=128 "not a git repository" with `GIT_CEILING_DIRECTORIES=<resolved temp root>`; `--verify HEAD` behaves identically (rc=0 b43d5b7 without, rc=128 with). The scrub is present at test_install.py:491-492 (`not k.startswith("GIT_") or k == "GIT_CEILING_DIRECTORIES"`), the docstring names GIT_DIR/GIT_WORK_TREE, and a leaked `GIT_DIR=C:/Users/Win10Pro/.git` was demonstrated to defeat the ceiling alone (rc=0, returns b43d5b7) - so scrubbing all `GIT_*` except the ceiling is the correct and necessary shape. evidence: .agentsflower/tasks/.runtime/T-377.evidence/T-377.isolation-demo.txt
- V-03: pass - `test_git_init_does_not_reinitialize_an_existing_repo` (test_install.py:499-503) now calls `install.install(self.repo, False, True, git_init=True)` - a dry run on the real repo the setUp `git init`s and commits - and asserts `dry.actions` contains no "git init" and no "git commit"; it then keeps the prior real-install assertions. Standalone run: 1/1 OK (0.316s). evidence: .agentsflower/tasks/.runtime/T-377.evidence/T-377.single-tests.txt
- V-04: pass - `git diff --name-only 83648cf^ 83648cf` lists only `.agentsflower/tests/test_install.py` (15+/3-); install.py is byte-identical across the boundary (blob 3b37e2af4190650c506db62e7b42957f0c6ccd2c on both sides); all 29 test_install.py tests green at the artifact SHA. evidence: .agentsflower/tasks/.runtime/T-377.evidence/T-377.supplementary.txt
New defects (outside the task):
- none observed
Cannot verify, needs:
- nothing; all criteria checked on this host (Windows, %TEMP% inside the C:/Users/Win10Pro work tree - the exact conditions of the original failure)
Proposed memory updates:
- known-issues.md: the 2026-11-13 `test_git_init_dry_run_creates_nothing` entry can be marked resolved at 83648cf (matches T-369's own proposal); the full-suite tolerance naming this test can be dropped after merge.
