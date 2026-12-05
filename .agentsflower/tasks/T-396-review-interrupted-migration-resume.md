# T-T-396: Review interrupted-migration resume (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-339 @ 1ae978a865928deac227778192ea18c2fa45da83
Independent check: none - independent reviewer

## Goal

Review-only verification of T-339's artifact at the exact
SHA `1ae978a865928deac227778192ea18c2fa45da83` in a fresh
detached checkout and session. Do not modify anything.

Read `git show 1ae978a865928deac227778192ea18c2fa45da83` and
judge:

- Detection: `migrating` on `.agentflow` presence + existing
  canonical, and `installed` accepting either layout - check
  the new conditions against the concrete repo states the
  migration itself produces (never-migrated, fully migrated,
  mid-rename, mid-merge-loop) for obvious misclassification.
- Resume check: the uncommitted-changes skip set (untracked
  moved-in files, merge-protected swaps) - list the actual
  skip conditions in the diff and confirm each names
  migration-produced churn only.
- Convergence: for the two interruption shapes the new tests
  pin, trace the re-run path in the diff and confirm the
  merge resumes rather than restarting or refusing.
- Tests: the three new tests pin Path.rename failures at the
  claimed steps; fixtures are real dirs, not mocks of the
  migration logic.
- Scope: install.py + test_install.py only.
- Honesty: every Result claim matches the code, incl. the
  Found-not-fixed disclosures (docs-less remnant ignored by
  plain install; _merge_protected/rmdir owned by T-341/T-342).
## Acceptance criteria

- [ ] R-01: Detection conditions are consistent with the
  four concrete migration states; no obvious misclassification.
- [ ] R-02: Every skip-set condition names migration churn;
  the disclosed trade-off matches the code.
- [ ] R-03: The traced re-run path resumes the merge for
  both pinned interruption shapes.
- [ ] R-04: Tests inject at the pinned steps with real
  filesystem fixtures.
- [ ] R-05: Diff scope is the two allowed files; no Result
  claim contradicts the code.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (exit 0 on the detached checkout; also run as `git diff --check 1ae978a^ 1ae978a` against the commit itself - clean. Evidence: .agentsflower/tasks/.runtime/T-396.evidence/T-396.git-diff-check.txt)
Criteria:
- R-01: pass - traced the new `migrating`/`installed` conditions in .agentsflower/tools/install.py:466-475 against all four states the migration produces. Never-migrated (`.agentflow` with docs, no `.agentsflower`): `migrating` via `legacy`. Fully migrated (canonical docs, no `.agentflow`): `legacy_flow.is_dir()` false -> normal update. Mid-rename: the rename is atomic, so only the two states above can exist - no misclassification possible. Mid-merge-loop (canonical docs moved over + docs-less `.agentflow` remnant): `migrating` via `canonical_flow.exists()` and `resuming = migrating and not legacy` selects the canonical side for the dirty check; both-docs still refuses earlier as ambiguous (pre-existing guard), matching the comment. The old code (`not canonical and legacy`) missed exactly this remnant state and then refused on its own churn - the reported bug. Side note, not a misclassification of a migration-produced state: any docs-less `.agentflow` directory next to `.agentsflower` (even one the migration did not create) now counts as a remnant on `--update` and its non-conflicting items move into `.agentsflower` - a deliberate heuristic widening, bounded to the legacy layout name.
- R-02: pass - the resume skip set in install.py:494-496 has exactly two conditions, both naming migration churn: `st.startswith("??")` covers files `item.rename(dst)` moved into canonical (always untracked adds), and `rel.split("/", 1)[0] in MERGE_PROTECTED` covers `state/`/`tasks/`, the only places `_merge_protected` writes or parks swaps. `.agentflow`-side deletions never enter the check (`check_flow = canonical_flow`). A tracked canonical edit outside state/tasks still lands in `changed` and refuses. The disclosed trade-off matches the code: a genuine uncommitted canonical edit under state/+tasks/ next to a remnant is skipped and merged (content preserved as winner or `.loser` in the leftover) rather than refused.
- R-03: pass - traced both pinned re-run shapes. Rename failure: `.agentflow` intact with docs -> `resuming` false -> committed legacy side passes the dirty check -> atomic rename re-runs -> converges; test_interrupted_rename_retry_converges asserts tree equality with an uninterrupted reference run. Merge-loop failure on `tasks`: remnant holds parked losers + `tasks/` -> re-run has `resuming` true -> churn skipped -> loop moves `tasks/`, losers stay -> `.agentflow` renamed to `.agentflow-migrated-leftover`, identical to the reference run's outcome; test_interrupted_merge_loop_retry_converges asserts the same tree. Neither shape restarts wholesale or refuses.
- R-04: pass - all three tests inject through `patch.object(Path, "rename", self.rename_failing_on(src, dst))`, the pinned mechanism, raising OSError on the matching call (wholesale rename; last merge-loop item `tasks`; first item `docs`). Fixtures are real git repos and real directories (`make_repo`, `make_legacy_install`, `make_partial_canonical`); `tree_snapshot` diffs real trees. Ran them plus the neighboring migration tests at the verified SHA: all pass; full `python -m unittest discover -s .agentsflower/tests` -> 827 tests, OK (skipped=6). Evidence: .agentsflower/tasks/.runtime/T-396.evidence/T-396.new-and-migration-tests.txt, .agentsflower/tasks/.runtime/T-396.evidence/T-396.full-suite-summary.txt
- R-05: pass - `git show --stat` touches only .agentsflower/tools/install.py (+23/-9) and .agentsflower/tests/test_install.py (+157/-25), both in `Allowed files`; `_merge_protected` and the rmdir/leftover path are untouched (T-341/T-342), as disclosed. Every Result claim verified against the code: detection conditions, canonical-side dirty check with untracked + merge-protected skips, and the found-not-fixed disclosures (plain install ignores a docs-less remnant when no canonical exists - confirmed: `installed` false -> fresh install proceeds, remnant ignored; with canonical it refuses as already installed, never merging it).
New defects (outside the task):
- none
Cannot verify, needs:
- nothing - review completed in the detached checkout of 1ae978a
Proposed memory updates:
- none
