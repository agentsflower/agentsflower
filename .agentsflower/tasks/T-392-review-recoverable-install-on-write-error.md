# T-T-392: Review recoverable install on write error (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-240 @ d8b12a3082be1db5bafd184a196425dc8ddd90b8
Independent check: none - independent reviewer

## Goal

Review-only verification of T-240's artifact at the exact
SHA `d8b12a3082be1db5bafd184a196425dc8ddd90b8` in a fresh
detached checkout and session. Do not modify anything.

Read `git show d8b12a3082be1db5bafd184a196425dc8ddd90b8` and
judge:

- Rollback correctness: pre-write bytes recorded for every path
  Plan.write/Plan.copy touches (incl. overwrite case), created
  dirs tracked, rollback removes created files + restores
  overwritten bytes + removes created dirs in safe order.
- Coverage: the try/except wraps the WHOLE write phase - every
  plan.write/plan.copy/git-write/register call inside it; a
  BaseException still rolls back and re-raises.
- Registration: register_project moved after the last write so
  a rolled-back run cannot leave a phantom registry entry.
- Boundary: pre-existing files the run did not touch are never
  removed; dry-run unaffected (no writes occur).
- Tests: both injection points drive real failures with nonzero
  assertions of the final state.
- Scope: install.py + test_install.py only.
- Honesty: every Result claim matches the code.
## Acceptance criteria

- [ ] R-01: Rollback restores overwritten bytes and removes
  created files/dirs in safe order.
- [ ] R-02: The except wraps every write-phase side effect;
  rollback runs before re-raise.
- [ ] R-03: Registration cannot fire on a rolled-back run.
- [ ] R-04: Untouched user files never removed; dry-run
  unaffected.
- [ ] R-05: Tests cover both injection points; diff scope is
  the two allowed files; no Result claim contradicts code.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (clean on the detached worktree and on the d8b12a30 commit diff; evidence: .agentsflower/tasks/.runtime/T-392.evidence/T-392.git-diff-check.txt - empty file)
Criteria:
- R-01: pass - Plan._record captures pre-write bytes (None when absent) before every write_text/copy2, deduplicated so the pre-run state wins on repeat destinations including the overwrite case; _mkdir records every missing ancestor it creates; rollback() unlinks created files / writes back recorded bytes first, then rmdir's created dirs sorted deepest-first (len(p.parts) desc). Verified end-to-end: after the injected failure .agentsflower is absent, AGENTS.md byte-equal to the user's content, git status --porcelain clean. evidence: the installer module lines 178-210, .agentsflower/tasks/.runtime/T-392.evidence/T-392.commit-d8b12a30.diff
- R-02: pass - the try at install.py:502 wraps the whole write phase: migration renames, migrate_mcp_configs, the owned-file copy loop, stub writes, template-source.json, workspace.json, AGENTS/CLAUDE merges, .gitignore, .claude/commands, the MCP merge, the initial-commit git calls and register_project; every plan.write/plan.copy call site (grep: 316, 391 via helpers invoked inside, 535-587 direct) executes within it. except BaseException -> plan.rollback() -> raise at 632-638 rolls back before re-raise, covering SystemExit/KeyboardInterrupt too. Note, not a defect: `git init` (--git-init) runs before the try at 439/444 - its own failure leaves nothing to roll back and its success leaves exactly the repository the retry needs. evidence: the installer module lines 502-638
- R-03: pass - register_project is inside `if not dry` at 626-631, the last statement of the write phase after the git-commit block; any earlier failure jumps to except before it can fire, so no phantom registry entry on a rolled-back run. evidence: the installer module lines 626-631, .agentsflower/tasks/.runtime/T-392.evidence/T-392.commit-d8b12a30.diff
- R-04: pass - rollback touches only paths in prior (this run's write/copy destinations) and dirs in new_dirs (recorded only while `not p.exists()` - a pre-existing dir is never listed; rmdir only removes empty dirs); untouched user files are never candidates, and a pre-existing directory at a destination survives (read_bytes -> None -> unlink raises OSError -> kept). Dry mode skips _record/_mkdir/write entirely so both maps stay empty and test_dry_run_writes_nothing asserts an unchanged tree. Narrow edge, not a defect: an existing-but-unreadable file maps to None, so under a write-only-ACL the rollback would unlink rather than restore it - no better recovery exists when the content was never readable. evidence: the installer module lines 178-226, the install test file lines 82-87
- R-05: pass - both injection points drive real failures with nonzero final-state assertions: test_failed_copy_rolls_back_and_plain_retry_installs (Plan.copy raises OSError at call 5) and test_failed_write_restores_preexisting_user_files (Plan.write raises OSError on CLAUDE.md after AGENTS.md was merged); both assert .agentsflower absent, byte-restored AGENTS.md, clean git status, and a successful plain re-run - and pass (31/31 in test_install.py). Diff scope is exactly the two allowed files (git show --name-only). No T-240 Result claim contradicts the code; its suite claim matches this run exactly: "Ran 810 tests", "OK (skipped=6)", 0 failures, and T-240's verbatim tolerant suite check exits 0. evidence: .agentsflower/tasks/.runtime/T-392.evidence/T-392.full-suite.txt, .agentsflower/tasks/.runtime/T-392.evidence/T-392.test-install-run.txt, .agentsflower/tasks/.runtime/T-392.evidence/T-392.commit-d8b12a30.diff
New defects (outside the task):
- none; observations only: legacy-migration renames are deliberately not undone by rollback (documented in rollback()'s docstring - the re-run's partial-migration branch handles it and _record preserves migrated bytes on overwrites); a failed _mkdir partway can leave untracked empty ancestor dirs (benign for retry); rollback restores bytes, not original mode/mtime, on overwritten files.
Cannot verify, needs:
- nothing
Proposed memory updates:
- none
