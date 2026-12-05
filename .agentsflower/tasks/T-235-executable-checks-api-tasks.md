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
Outcome: completed
Change: 4335e0b4170320c497594355454c1dbf3b390fe8 on t-235-executable-checks-api-tasks
Files:
- .agentsflower/tools/studio.py - register_task_pool reads a payload `checks` list (or single string) and emits every check as a backticked bullet `- `cmd`` in the generated ## Checks section; an absent or empty payload keeps the unittest-discover default, now in the same parseable form
- .agentsflower/tools/gate.py - evaluate() (shared by `verify` and `done`) adds a diagnosable problem for a developer task whose parsed ## Checks has zero executable commands, so it cannot pass as if checked
- .agentsflower/tests/test_studio.py - TestTaskSynthesisAndPool gains three register-pool tests: default check parses via gate.commands(), a payload checks list reaches the file as executable bullets, an empty payload keeps the default
- .agentsflower/tests/test_gate.py - new suite (disposable repos, .agentsflower layout): zero-command refusal for plain bullets and for an empty section, failing-check refusal, and a register -> parse -> verify walk on a pool-registered Task File
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (142 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p "test_gate.py"` -> pass (4 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> pass (846 passed / 0 failed / 6 skipped)
- `git diff --check` -> pass
Criteria:
- C-01: pass - generated ## Checks bullets are backticked; test_batch_register_pool_emits_executable_default_check asserts gate.commands(gate.section(text,"Checks")) == ["python -m unittest discover -s .agentsflower/tests"] on the API-created file evidence: .agentsflower/tools/studio.py
- C-02: pass - payload checks are written as `- `cmd`` bullets each (test_batch_register_pool_writes_payload_checks, two commands incl. quoted args); checks:[] keeps the default (test_batch_register_pool_empty_checks_keeps_default) evidence: .agentsflower/tools/studio.py, .agentsflower/tests/test_studio.py
- C-03: pass - evaluate() appends "## Checks gives no executable commands (a check bullet must wrap the command in backticks)"; test_zero_executable_commands_fails_verify and test_empty_checks_section_fails_verify assert verify exits nonzero naming the reason evidence: .agentsflower/tools/gate.py, .agentsflower/tests/test_gate.py
- C-04: pass - test_failing_check_command_refuses: `python -c "import sys;sys.exit(3)"` check -> verify nonzero with "check failed (exit N)" on the existing path evidence: .agentsflower/tests/test_gate.py
- C-05: pass - test_register_parse_verify_walk runs studio.register_task_pool on a disposable repo, gate.py task parses checks==['python -c "print(1)"'], worktree+commit+Result, gate.py verify exits 0 with "check exit 0"; C-01..C-04 each have nonzero executing coverage evidence: .agentsflower/tests/test_gate.py, .agentsflower/tests/test_studio.py
Found, not fixed:
- /api/task/create (studio.py ~4503) emits the same non-backticked Checks bullet - outside scope ("other studio endpoints"); the endpoint is synthesis-gated today, and a task written through it would now refuse verify under C-03
- .agentsflower/tasks/_template.md documents "a check without a command ... give the task a Tester"; a developer task whose Checks are ALL manual lines (zero commands) now refuses verify even with a done tester - intended by C-03, but the template hint no longer mentions that consequence
Proposed memory updates:
- none beyond the two scope notes above (worker writes no Canonical Memory)
