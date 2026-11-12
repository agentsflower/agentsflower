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
