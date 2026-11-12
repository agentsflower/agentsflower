# T-327: Verify foreign staged files excluded (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-241 @ fd9f616220503dd1bc3ff70876848136b36ebec2
Independent check: none - independent verifier

## Goal

Independently verify T-241's artifact at the exact SHA `fd9f616220503dd1bc3ff70876848136b36ebec2`
in a fresh detached checkout and session. T-241 changed install.py's
initial commit to be assembled from a throwaway index seeded only with
install-owned paths (commit-tree plumbing), so foreign pre-staged files
stay staged but uncommitted.

Procedure, fixed: (1) read the changed code and its caller surface at
this SHA; (2) drive the changed behavior with real inputs proving the
fixed semantics; (3) check error/edge paths are unchanged; (4) run the
Checks; (5) mutation check - temporarily break the fix and confirm the
new tests fail, restore, confirm green; (6) pre-fix baseline - drive the
same inputs on the parent commit and show the defect reproduced there;
(7) exercise the real caller chain end-to-end, not only unit seams.

## Acceptance criteria

- [ ] V-01: With a foreign file staged (fully and partially staged) in the
  target index before install, the created initial commit contains only
  install-owned files - reproduced on a real disposable install, not just
  the unit test.
- [ ] V-02: Foreign files' staged state AND staged contents survive the
  install intact (prove via `git show :<file>`).
- [ ] V-03: No-repo/empty-index and already-in-repo installs behave
  exactly as before (regression guard).
- [ ] V-04: The commit-tree plumbing does not leak GIT_INDEX_FILE into
  the caller's environment or subsequent git operations.
- [ ] V-90: Mutation check - temporarily break the fix and confirm the
  new tests fail; restore and confirm green.
- [ ] V-91: Pre-fix baseline - the same fixture on the parent commit
  reproduces the foreign-file sweep; show before/after evidence.
- [ ] V-92: `git diff --check` clean.
- [ ] V-93: Caller chain - the fix is exercised through the real install
  entry point (`install.py` CLI), not only the internal function.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"` -> pass (27 passed / 0 failed)
- `git diff --check` -> pass (no output; also clean on the fd9f616^..fd9f616 range)
Criteria:
- V-01: pass - real disposable install via the CLI; commit 13a11d5 contains only install-owned files; fully-staged 'draft.md' and 'user-note.md' (staged inside the flow dir) plus partially-staged 'staged.txt' all absent - evidence: .agentsflower/tasks/.runtime/T-327.evidence/T-327.v01_real_install.txt
- V-02: pass - staged state kept (porcelain 'A '/'AM'), staged contents kept (`git show :staged.txt` -> 'staged version'), worktree keeps 'worktree version' - evidence: .agentsflower/tasks/.runtime/T-327.evidence/T-327.v01_real_install.txt
- V-03: pass - true no-repo and inside-other-repo targets STOP with exit 1 and write nothing; empty-index repo gets commit 70c63ff; repo with existing HEAD keeps 2e397c9, gains no commit, foreign 'foreign.txt' stays staged - evidence: .agentsflower/tasks/.runtime/T-327.evidence/T-327.v03ab_regressions.txt
- V-03: pass - already-in-repo run detail (HEAD unchanged, staged contents intact, install files left untracked) - evidence: .agentsflower/tasks/.runtime/T-327.evidence/T-327.v03_regressions.txt
- V-04: pass - os.environ has no GIT_INDEX_FILE before or after install.install(); zero 'agentsflower-index-*' leftovers in TEMP; post-install `git add` lands in the real index - evidence: .agentsflower/tasks/.runtime/T-327.evidence/T-327.v04_index_leak.txt
- V-90: pass - mutation (dropped GIT_INDEX_FILE from the throwaway env) makes the new test FAIL with 'draft.md' swept into the commit; file restored, test OK again, worktree clean - evidence: .agentsflower/tasks/.runtime/T-327.evidence/T-327.v90_mutation.txt
- V-91: pass - parent 96639b7 install on the identical fixture sweeps all three foreign files into commit d196df1 (only 'M staged.txt' left in status) - evidence: .agentsflower/tasks/.runtime/T-327.evidence/T-327.v91_prefix_baseline.txt
- V-92: pass - `git diff --check` exit 0 verbatim and on the changed range (see Checks above)
- V-93: pass - every functional run invoked `python .agentsflower/tools/install.py <repo>` end-to-end (main -> install -> commit-tree plumbing), not the internal function - evidence: .agentsflower/tasks/.runtime/T-327.evidence/T-327.v01_real_install.txt
New defects (outside the task):
- none
Cannot verify, needs:
- nothing
Proposed memory updates:
- none
