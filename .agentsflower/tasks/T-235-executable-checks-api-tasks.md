# T-235: Executable Checks for API-created tasks (F02a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-235-executable-checks-api-tasks
Worktree: E:/Projects/AgentFlow/worktrees/t-235-executable-checks-api-tasks
Resume: none

## Goal

Tasks created through the Studio API carry checks that never execute:
`register_task_pool` writes the generated `## Checks` section as a plain
bullet `- python -m unittest ...` while `gate.py`'s `commands()` only
extracts BACKTICK-quoted commands from bullets - so the parsed task has
zero commands and its declared Checks are silently inert. Additionally a
`checks` field supplied in the API payload is ignored entirely (only the
hardcoded default bullet is written).

Make API-created tasks verifiable: payload-supplied `checks` (when
present) are written into the Task File, generated Checks are emitted in
the form `commands()` actually parses (backticked command inside the
bullet), so every parsed task has nonempty executable commands. On the
gate side, a task whose `## Checks` parses to zero commands must not pass
verification as if checked - the empty-commands case fails diagnosably,
and a failing check command already refuses as today. Keep existing
hand-written task files working (their backticked checks are already
parsed).

## Read first

- `.agentsflower/tools/studio.py` `register_task_pool` task_lines (~line
  1219) and the payload fields it reads; `commands()` in gate.py (~104)
- `.agentsflower/tools/gate.py` where parsed commands feed verify
- `.agentsflower/tests/test_studio.py`, `.agentsflower/tests/test_gate.py`

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tools/gate.py`
- `.agentsflower/tests/test_studio.py`
- `.agentsflower/tests/test_gate.py`

## Do not touch

- Other gate.py criteria/verdict machinery, other studio endpoints,
  the hand-written Task File format beyond the Checks bullet form,
  state files, remotes.

## Acceptance criteria

- [ ] C-01: An API-created task's parsed `commands()` is nonempty - the
  generated Checks section uses the backticked form gate.py extracts.
- [ ] C-02: A payload `checks` list reaches the Task File's Checks
  section (each an executable command bullet); absent payload keeps the
  current default.
- [ ] C-03: A parsed task with zero executable commands fails
  verification diagnosably rather than passing unchecked.
- [ ] C-04: A failing check command refuses exactly as today (regression
  guard on the existing check-failure path).
- [ ] C-05: Regression coverage executes nonzero cases for C-01..C-04,
  including an end-to-end register -> parse -> verify walk.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `python -m unittest discover -s .agentsflower/tests -p "test_gate.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
