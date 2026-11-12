# T-328: Review foreign staged files excluded (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-241 @ fd9f616220503dd1bc3ff70876848136b36ebec2
Independent check: none - independent reviewer

## Goal

Independent code review of T-241's artifact at the exact SHA `fd9f616220503dd1bc3ff70876848136b36ebec2`
in a fresh detached checkout. This is REVIEW, not functional testing: read
the diff closely and judge scope fidelity, regression coverage quality,
and hidden behavior. Report findings; do not modify anything.

## Acceptance criteria

- [ ] R-01: Scope fidelity - every changed file is inside the task's
  Allowed list; nothing else changed.
- [ ] R-02: No weakened or deleted tests; new coverage asserts real
  behavior (not just shapes) for each acceptance criterion.
- [ ] R-03: The mechanism is correct for the stated defect - verified
  against the code/spec, not assumed; the throwaway-index commit-tree
  path cannot leak or corrupt the caller's index; adjacent git plumbing
  preserved.
- [ ] R-04: Error handling and classification preserved: failure shapes
  identical to before the change (dry-run, in-repo, write-error paths).
- [ ] R-05: No hidden behavior: no unrelated edits, no debug leftovers,
  no commented-out logic, no new network/destructive calls; the
  plumbing change does not bypass user commit hooks in a way that
  changes documented behavior.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"` -> pass (27 passed / 0 failed, 52.6s, detached fd9f616 checkout)
- `git diff --check` -> pass (working tree clean; re-run on fd9f616~1..fd9f616 also clean)
Criteria:
- R-01: pass - fd9f616 changes exactly 2 files, both inside the task's Allowed list: .agentsflower/tools/install.py (+21/-3) and .agentsflower/tests/test_install.py (+29/-0); single commit, nothing else. evidence: .agentsflower/tasks/.runtime/T-328.evidence/T-328.review-scope.txt
- R-02: pass - additions only in the test file, nothing deleted or weakened; test_initial_commit_excludes_foreign_staged_files asserts real git outcomes (HEAD file list, porcelain status, `git show :staged.txt` staged blob, worktree bytes) covering F-01/F-02/F-04; F-03 stays covered by the unchanged git-init/dry-run tests. Mutation check: the same test against install.py at fd9f616~1 FAILS with foreign files in the commit, so it detects the real defect. evidence: .agentsflower/tasks/.runtime/T-328.evidence/T-328.mutation-old-code-fails.txt, .agentsflower/tasks/.runtime/T-328.evidence/T-328.check-test_install.txt
- R-03: pass - mechanism verified against the code: a deleted-then-recreated temp GIT_INDEX_FILE is seeded only with plan.written rels; write-tree + commit-tree + update-ref HEAD build the commit without ever touching the caller's index, so foreign staged entries and their blobs survive (the :staged.txt assertion proves it) and cannot leak. The retained real-index `git add rels` keeps installed files clean after the ref move - adjacent plumbing preserved. Disclosed edge: empty rels now yields an empty-tree commit where bare `git commit` on a truly empty index would fail; the only previously-successful empty-rels path was the defect itself. Notes: write-tree/commit-tree stderr is captured into CalledProcessError instead of printed; update-ref carries no old-value guard (same TOCTOU class as the old commit call).
- R-04: pass - every new line sits under `if not dry` (dry-run output shape identical); inside_repo resolution via `-C target` and target-relative rels unchanged; failures still surface as CalledProcessError via check=True, the temp index is cleaned in `finally` with missing_ok, and post-add failure residue is identical (install files staged, no commit). Only new exception type is OSError from mkstemp on a dead temp dir - same fatal-propagation shape.
- R-05: pass - no unrelated edits, no debug leftovers, no commented-out logic, no new network or destructive calls; update-ref writes only the unborn-HEAD branch ref. commit-tree skips the user commit hooks `git commit` ran, but hook execution was never documented (module docstring and CHANGELOG promise only "installed files only"); skipping hooks also closes a foreign-hook injection path and the dev Result discloses it.
New defects (outside the task):
- none found
Cannot verify, needs:
- none
Proposed memory updates:
- install.py's initial commit is assembled via plumbing (throwaway GIT_INDEX_FILE + write-tree + commit-tree + update-ref HEAD); pre-staged foreign index entries and user commit hooks cannot leak files into it.
