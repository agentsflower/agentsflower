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
Outcome: completed
Change: 042495a6798936d3690e5e69a38fa56f13a59cbb on t-243-full-requirements-extraction
Files:
- .agentsflower/tools/studio.py - removed the three `[:6]` truncations in `_extract_discussion_items` (inline-numbered, per-line numbered/bulleted, plain-line paths); all detected items are now returned
- .agentsflower/tests/test_studio.py - added test_extract_discussion_items_returns_full_long_list, test_extract_discussion_items_short_list_unchanged, test_synthesize_long_discussion_maps_every_requirement_to_a_task
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (856 passed / 0 failed, 6 skipped)
- `git diff --check` -> pass
Criteria:
- E-01: pass - 10-requirement discussions yield exactly 10 items across all three extraction paths (inline `N.`, `-` bullets, plain lines), verified by test_extract_discussion_items_returns_full_long_list and test_synthesize_long_discussion_maps_every_requirement_to_a_task in .agentsflower/tests/test_studio.py; the cap constant was deleted in .agentsflower/tools/studio.py, not raised
- E-02: pass - each item maps 1:1 to a task with a unique `T-\d+` id and `goal` equal to its requirement text; the endpoint test asserts len(set(ids)) == 10 and goal set == requirement set (.agentsflower/tests/test_studio.py)
- E-03: pass - <6-item behavior unchanged (same order and content) per test_extract_discussion_items_short_list_unchanged plus pre-existing 2/3/4-item synthesis tests in .agentsflower/tests/test_studio.py
- E-04: pass - two new long-list cases execute: the extractor unit test and the `/api/task/synthesize` endpoint test; both failed pre-fix (10 items -> 6) and pass post-fix
Found, not fixed:
- none observed
Proposed memory updates:
- none
