# T-244: Selected product file scope (F06b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-243
Independent check: tester
Branch: t-244-selected-file-scope
Worktree: E:/Projects/AgentFlow/worktrees/t-244-selected-file-scope
Resume: none

## Goal

`synthesize_tasks_from_chat` must scope generated tasks to the user-selected product files: unknown/unselected files must not be silently replaced with default tools/studio.py/test paths. When the mapping is uncertain the task must say so explicitly instead of asserting bogus Allowed files.

## Read first

- `.agentsflower/tools/studio.py` (`synthesize_tasks_from_chat` file-scoping branch)
- `.agentsflower/tests/test_studio.py`

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] S-01: Generated Allowed files reflect the selected product files; no silent fallback
  to tools/studio.py/test_studio.py for unrelated selections.
- [ ] S-02: Unresolvable file selections surface an explicit uncertainty marker.
- [ ] S-03: Well-known selections keep current correct mapping.
- [ ] S-04: Regression coverage executes nonzero selection cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
