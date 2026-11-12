# T-237: Preserve partial state on migration (F03a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-237-migration-preserve-partial
Worktree: E:/Projects/AgentFlow/worktrees/t-237-migration-preserve-partial
Resume: none

## Goal

In `install.py`'s interrupted-migration merge (the `else` branch after
`legacy_flow.rename(canonical_flow)`, ~line 421-434): when a partial
`.agentsflower/` already exists alongside legacy `.agentflow/`, each
conflicting path keeps the canonical file and the legacy file is shuffled
to a leftover dir. For PROJECT-OWNED state (`state/` subtree and `tasks/`
tree), that's data loss: a fresh stub `state/tasks.md` in the partial
canonical silently wins over the legacy project's REAL ledger rows and
Task Files, orphaning active tasks.

Mechanism, pinned: inside that merge loop, treat `state/` and `tasks/`
as merge-protected subtrees. On a name conflict under them, prefer the
file with real content (the legacy one when the canonical file is a stub
or smaller; a simple size/content heuristic is fine - do not merge
ledger rows line-by-line). Move non-conflicting items as today, keep the
leftover-dir fallback for anything still ambiguous. Migration output
(rename, MCP migration, stub creation) unchanged.

## Read first

- `.agentsflower/tools/install.py` (~lines 415-435, the merge loop;
  STUBS dict ~line 74 for what a stub looks like)
- `.agentsflower/tests/test_install.py` for migration fixtures

## Allowed files

- `.agentsflower/tools/install.py`
- `.agentsflower/tests/test_install.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.
- The fresh-install and clean-migration (no canonical) paths.

## Acceptance criteria

- [ ] M-01: Fixture: `.agentflow/` holding a populated `state/tasks.md`
  and Task Files + partial `.agentsflower/` holding only stubs -> after
  install, the real ledger rows and Task Files are active in
  `.agentsflower/`, not orphaned in a leftover dir.
- [ ] M-02: When canonical state is the richer one, it still wins (no
  regression for the normal partial-migration case).
- [ ] M-03: Clean migration (no `.agentsflower` at all) still renames
  wholesale; fresh install unchanged.
- [ ] M-04: Regression coverage executes nonzero cases for M-01/M-02/M-03.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: b489378 on t-237-migration-preserve-partial
Files:
- .agentsflower/tools/install.py - MERGE_PROTECTED = ("state", "tasks"); new _prefer_legacy (stub-or-smaller heuristic: untouched install stub or smaller canonical file loses to the legacy file) and _merge_protected (recursive file-by-file merge of protected subtrees; the loser keeps the winner's legacy path so it lands in the leftover dir - nothing deleted; emptied source dirs are rmdir'd); the interrupted-migration else-branch now routes state/ and tasks/ dir-vs-dir conflicts through it
- .agentsflower/tests/test_install.py - make_legacy_install fixture plus three regression tests (M-01/M-02/M-03)
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"` -> pass (26 passed / 0 failed, run with TEMP/TMP outside the home-repo git tree; see Found, not fixed)
- `python -m unittest discover -s .agentsflower/tests` -> pass (703 ran / 0 failed, 6 skipped, same TEMP override)
- `git diff --check` -> pass
Criteria:
- M-01: pass - .agentsflower/tests/test_install.py test_partial_migration_real_legacy_state_wins_over_stubs: partial .agentsflower holding only stubs + legacy .agentflow with real ledger row and Task File -> real state/tasks.md, decisions.md, session-log.md, docs/project-rules.md and tasks/T-001-real-task.md active in .agentsflower/; losing stubs preserved in .agentflow-migrated-leftover/
- M-02: pass - .agentsflower/tests/test_install.py test_partial_migration_keeps_richer_canonical_state: bigger non-stub canonical tasks.md stays active (legacy file goes to leftover); bigger legacy session-log.md beats smaller non-stub canonical file (canonical loser lands in leftover)
- M-03: pass - .agentsflower/tests/test_install.py test_clean_migration_renames_wholesale: no .agentsflower -> legacy dir renamed wholesale, no leftover; fresh-install path untouched (existing tests green)
- M-04: pass - the three tests run real install() calls on nonzero fixtures (committed .agentflow install with state/ and tasks/ content, partial .agentsflower in M-01/M-02)
Found, not fixed:
- test_install.InstallTests.test_git_init_dry_run_creates_nothing fails on this machine under default %TEMP%: C:\Users\Win10Pro is itself a git repository, so `git rev-parse --verify HEAD` inside the disposable temp folder resolves the home repo HEAD and no "git commit" action is planned. Reproduced on the base (stashed) code - pre-existing environmental failure, unrelated to this change; the full file passes 26/26 with TEMP/TMP redirected outside that tree.
Proposed memory updates:
- known-issues.md: test_git_init_dry_run_creates_nothing (and any test assuming a repo-free %TEMP%) fails when the temp dir sits inside an enclosing git work tree, e.g. C:\Users\Win10Pro being a git repo; rerun with TEMP/TMP outside it or make the fixture independent of ambient git state.
