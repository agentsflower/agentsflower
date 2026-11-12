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
