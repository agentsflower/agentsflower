# T-243: Full requirements extraction (F06a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-243-full-requirements-extraction
Worktree: E:/Projects/AgentFlow/worktrees/t-243-full-requirements-extraction
Resume: none

## Goal

`_extract_discussion_items` in `studio.py` truncates requirement lists at ~6 items. A discussion with 8+ requirements must extract all of them, each individually linkable to a generated task - no silent cap, no merged-and-lost tail.

## Read first

- `.agentsflower/tools/studio.py` (`_extract_discussion_items`, `synthesize_tasks_from_chat`)
- `.agentsflower/tests/test_studio.py`

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] E-01: An 8+ requirement discussion yields 8+ extracted items (prove the real count, not
  a bumped constant).
- [ ] E-02: Every extracted requirement is individually addressable/linkable to a task.
- [ ] E-03: Short discussions (<6 items) behave exactly as before.
- [ ] E-04: Regression coverage executes nonzero long-list cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
