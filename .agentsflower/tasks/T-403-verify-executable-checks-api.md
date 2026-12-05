# T-T-403: Verify executable checks API (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-235 @ 4335e0b4170320c497594355454c1dbf3b390fe8
Independent check: none - independent verifier

## Goal

Independently verify T-235's artifact at the exact SHA
`4335e0b4170320c497594355454c1dbf3b390fe8` in a fresh
detached checkout and session. T-235 made register_task_pool
emit every payload check as a backticked bullet in the
generated ## Checks section (absent/empty keeps the unittest
default in the same parseable form), and made gate.evaluate()
refuse a developer task whose ## Checks parses to zero
executable commands.

Procedure, fixed: (1) read the diff and Result - studio.py,
gate.py, test_studio.py, test_gate.py only; (2) run
test_studio.py and test_gate.py green; (3) independently
drive register_task_pool on a disposable repo with a payload
checks list (two commands incl. quoted args), an empty list,
and no key: parse each generated file's ## Checks via
gate.commands() and confirm the commands are exactly what
was sent / the default; (4) independently prove the gate
refusal: a disposable developer task with a Checks section
of plain non-backticked bullets (and another with an empty
section) fails gate verify naming the zero-executable
reason; (5) run the full register -> commit -> verify walk
on a disposable repo end to end.
## Acceptance criteria

- [ ] V-01: Payload checks land as parseable backticked
  bullets; absent/empty payloads keep the default - driven
  independently via gate.commands().
- [ ] V-02: Zero-executable Checks (plain bullets AND empty
  section) refuse verify with the diagnosable reason.
- [ ] V-03: A failing check command refuses verify with the
  exit code.
- [ ] V-04: The full register->parse->verify walk passes
  end to end on a disposable repo; test_studio.py and
  test_gate.py green.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `python -m unittest discover -s .agentsflower/tests -p "test_gate.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (142 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p "test_gate.py"` -> pass (4 passed / 0 failed)
- `git diff --check` -> pass
Criteria:
- V-01: pass - register_task_pool driven independently on a disposable repo: a payload list of two commands incl. quoted args lands as backticked bullets, an empty list and an absent key keep the unittest default; gate.commands() on each generated file returns exactly the sent commands or the default - evidence: .agentsflower/tasks/.runtime/T-403.evidence/T-403.t403_verify.py, .agentsflower/tasks/.runtime/T-403.evidence/T-403.t403_verify.log
- V-02: pass - a disposable developer task with plain non-backticked bullets: `gate.py verify` exits 1 naming "## Checks gives no executable commands (a check bullet must wrap the command in backticks): the task cannot pass as checked"; a literally empty ## Checks section fails with the same diagnosable reason - evidence: .agentsflower/tasks/.runtime/T-403.evidence/T-403.t403_verify.log
- V-03: pass - a failing check command refuses verify: `gate.py verify` exits 1 with "check failed (exit 1): python -c \"import sys;sys.exit(3)\"" - the refusal names the command and its observed exit code - evidence: .agentsflower/tasks/.runtime/T-403.evidence/T-403.t403_verify.log
- V-04: pass - full walk on a disposable repo: register_task_pool -> generated file parses to ['python -c "print(1)"'] -> worktree commit -> Result -> `gate.py verify` exits 0 with "check exit 0"; test_studio.py and test_gate.py green - evidence: .agentsflower/tasks/.runtime/T-403.evidence/T-403.t403_verify.log, .agentsflower/tasks/.runtime/T-403.evidence/T-403.check_test_studio.txt, .agentsflower/tasks/.runtime/T-403.evidence/T-403.check_test_gate.txt
New defects (outside the task):
- /api/task/create (studio.py ~4508) still writes a non-backticked default Checks bullet; a task created through it parses to zero commands and now refuses verify. Confirmed in the checked commit - same observation as the developer's found-not-fixed note.
- On Windows, gate.py's shell() runs checks via `powershell -Command`, which normalizes any failing native command's exit code to 1 (reproduced: `cmd /c exit 7` reports exit 1); refusal stays correct but the real exit code is lost unless the check calls `exit` itself - pre-existing behavior, unchanged by T-235.
Cannot verify, needs:
- none
Proposed memory updates:
- none
