# T-411: Verify full requirements extraction (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-243 @ 042495a6798936d3690e5e69a38fa56f13a59cbb
Independent check: none - independent verifier

## Goal

Independently verify T-243's artifact at the exact SHA
`042495a6798936d3690e5e69a38fa56f13a59cbb` in a fresh
detached checkout and session. T-243 removed three `[:6]`
truncations in studio.py `_extract_discussion_items`
(inline-numbered, per-line numbered/bulleted, plain-line
paths) and added three tests in test_studio.py proving
full-length extraction and per-requirement task mapping.

Procedure, fixed: (1) read `git show
042495a6798936d3690e5e69a38fa56f13a59cbb` - studio.py and
test_studio.py only; (2) run test_studio.py green; (3)
independently drive `_extract_discussion_items` with a
10-requirement discussion in each of the three formats -
confirm 10 items each, order preserved, no cap; (4) drive
the `/api/task/synthesize` endpoint with a long discussion
- confirm every requirement maps to a distinct task id and
goal text; (5) confirm short discussions (2-4 items)
behave exactly as before; (6) scan studio.py for any
remaining `[:N]` truncation on extraction paths.

## Acceptance criteria

- [ ] V-01: All three extraction paths return full lists;
  no residual cap.
- [ ] V-02: Synthesize maps each requirement 1:1 to a
  unique task id and goal.
- [ ] V-03: Short-discussion behavior unchanged.
- [ ] V-04: The new tests execute real extraction and
  endpoint paths, not mocks.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (145 passed / 0 failed, 83.5s)
- `git diff --check` -> pass (exit 0, no whitespace errors)
Criteria:
- V-01: pass - all three formats returned all 10 items with order preserved; the diff shows all three six-item slices removed; the remaining slices in studio.py (title, item_files, clean) are string/display truncations, not item-count caps - evidence: .agentsflower/tasks/.runtime/T-411.evidence/T-411.drive_output.json .agentsflower/tasks/.runtime/T-411.evidence/T-411.commit.diff
- V-02: pass - a real HTTPServer POST to the synthesize endpoint returned 200 with 10 tasks having unique ids matching the T-number pattern and goals equal to the requirement set exactly - evidence: .agentsflower/tasks/.runtime/T-411.evidence/T-411.drive_output.json
- V-03: pass - short 2/3/4-item discussions all returned exact true; the single-line and empty fallbacks still return the 2-item synthetic pair unchanged - evidence: .agentsflower/tasks/.runtime/T-411.evidence/T-411.drive_output.json
- V-04: pass - the new tests call the real extractor directly and POST to a real HTTPServer running StudioHandler via urllib; only the project state dir is pinned for isolation, extraction and endpoint paths are not mocked - evidence: .agentsflower/tasks/.runtime/T-411.evidence/T-411.commit.diff .agentsflower/tasks/.runtime/T-411.evidence/T-411.drive_output.json
New defects (outside the task):
- none observed
Cannot verify, needs:
- nothing; all criteria checked at SHA 042495a6798936d3690e5e69a38fa56f13a59cbb in a clean detached worktree
Proposed memory updates:
- none
