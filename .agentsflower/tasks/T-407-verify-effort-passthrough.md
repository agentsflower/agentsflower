# T-407: Verify effort passthrough (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-236 @ 3e91b5a522f83735a13293315d0ba2951ad47461
Independent check: none - independent verifier

## Goal

Independently verify T-236's artifact at the exact SHA
`3e91b5a522f83735a13293315d0ba2951ad47461` in a fresh
detached checkout and session. T-236 changed
`register_task_pool` in studio.py to emit
`Model: <model>, effort=<effort>` on the task's Model
header line (was `Model: <model>` plus a separate
`Effort:` line nothing parses), and added
`EffortPassthroughTests` to test_gate.py covering
register -> gate.parse -> run_task.tool_argv.

Procedure, fixed: (1) read `git show
3e91b5a522f83735a13293315d0ba2951ad47461` - studio.py +
test_gate.py only; (2) run test_gate.py and test_studio.py
green; (3) in a scratch dir, register a pool task through
studio.register_task_pool with an effort payload and
confirm the generated Task File's Model line carries
`effort=` on the Model line; (4) feed that generated file
through gate.parse and confirm model+effort both parse;
(5) run tool_argv on the parsed task and confirm the
effort reaches the launcher argv for a claude-shaped tool
(`--effort`) and that a devin tool embeds the tier in
`--model` with no separate `--effort` flag; (6) confirm an
effort-less payload still writes a plain `Model:` line and
a malformed Model string still refuses parse.

## Acceptance criteria

- [ ] V-01: Pool-registered task carries effort on the
  Model line and it parses through gate to tool argv.
- [ ] V-02: Devin tool gets the tier inside --model with no
  separate --effort flag; claude gets --effort.
- [ ] V-03: No-effort payload and malformed Model strings
  behave as before (default / refusal).
- [ ] V-04: EffortPassthroughTests execute at the real
  argv boundary (register -> parse -> tool_argv), not
  mocked strings.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_gate.py"`
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_gate.py"` -> pass (8 passed / 0 failed) - evidence: .agentsflower/tasks/.runtime/T-407.evidence/T-407.check_test_gate.out.txt
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (142 passed / 0 failed) - evidence: .agentsflower/tasks/.runtime/T-407.evidence/T-407.check_test_studio.out.txt
- `git diff --check` -> pass (clean, exit 0) - evidence: .agentsflower/tasks/.runtime/T-407.evidence/T-407.check_git_diff_check.out.txt
Criteria:
- V-01: pass - evidence: .agentsflower/tasks/.runtime/T-407.evidence/T-407.verify_effort.out.txt .agentsflower/tasks/.runtime/T-407.evidence/T-407.diff_3e91b5a.txt
- V-02: pass - evidence: .agentsflower/tasks/.runtime/T-407.evidence/T-407.verify_effort.out.txt
- V-03: pass - evidence: .agentsflower/tasks/.runtime/T-407.evidence/T-407.verify_effort.out.txt
- V-04: pass - EffortPassthroughTests perform real register_task_pool against a real git repo with the copied tools, parse through the real gate.py subprocess, and call the real run_task.tool_argv; the only patching is env isolation, not mocked argv. My independent scratch run of the same boundary produced identical argv with no mocks. - evidence: .agentsflower/tasks/.runtime/T-407.evidence/T-407.diff_3e91b5a.txt .agentsflower/tasks/.runtime/T-407.evidence/T-407.check_test_gate.out.txt
New defects (outside the task):
- none
Cannot verify, needs:
- nothing - all criteria verified on detached HEAD 3e91b5a522f83735a13293315d0ba2951ad47461, worktree clean before and after.
Proposed memory updates:
- none
