# T-335: Verify argument quoting (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-252 @ 48d91401757fb7ed9215741aa614529b9cc63fe7
Independent check: none - independent verifier

## Goal

Independently verify T-252's artifact at the exact SHA `48d91401757fb7ed9215741aa614529b9cc63fe7` in a fresh
detached checkout and session. T-252 replaced `value.strip().split()`
in run_task.py `split_args` with shell-style quoting (quoted segments
stay one argv element, backslash escapes, no shell interpolation,
malformed quoting raises a diagnosable error).

Procedure, fixed: (1) read the changed code and its callers feeding
env-derived strings; (2) drive `split_args` directly and through the
real callers (`AGENTFLOW_<TOOL>_ARGS`, probe args) capturing the actual
spawned argv; (3) prove quoted paths with spaces stay ONE argv element
on POSIX and Windows spellings; (4) prove no shell metacharacter is
interpolated; (5) prove unquoted input splits identically to the old
behavior and malformed quoting errors rather than mis-splits;
(6) run the Checks; (7) mutation check - revert the splitter to the
naive `split()` and confirm the new tests fail, restore, confirm green;
(8) baseline - drive the same fixtures on the parent commit and show
the original shredding.

## Acceptance criteria

- [ ] V-01: A double- or single-quoted path with spaces stays ONE argv
  element end-to-end into the spawned argv - captured real argv, not
  only the function return.
- [ ] V-02: Windows-style (`C:\a b\c`) and POSIX-style paths both work
  under quoting; no shell metacharacter (`$`, backtick, `;`, `|`, `&`)
  is interpolated.
- [ ] V-03: Unquoted input splits identically to the naive behavior;
  existing callers unaffected.
- [ ] V-04: Malformed quoting (unbalanced quote) raises a diagnosable
  error, not a silent mis-split.
- [ ] V-05: The committed tests execute nonzero/error cases, not only
  happy paths.
- [ ] V-90: Mutation check - naive `split()` restored temporarily ->
  the new tests fail; real fix restored -> green.
- [ ] V-91: Baseline - same fixtures on the parent commit reproduce the
  original argv shredding.
- [ ] V-92: `git diff --check` clean; full suite green at this SHA (or
  failures identical on the unmodified base).
- [ ] V-93: Caller chain - drive a real `AGENTFLOW_<TOOL>_ARGS` env
  string through the real launch/probe path and show the captured argv
  elements (a fake CLI fixture or the probe path), proving the quoting
  reaches the spawned command.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"` -> pass (80 passed / 0 failed, 197.7s)
- `git diff --check` -> pass (clean worktree; also clean on the commit diff 48d9140~1..48d9140)
Criteria:
- V-01: pass - quoted path with spaces arrives as ONE element in the real spawned argv, captured from the child process itself (fake CLI dumps sys.argv): resource_check probe path got 'C:\My Tools\probe dir' as one element; worker path (tool_argv -> run_logged spawn) got 'C:\My Tools\x' as one element, no 'C:\My'/'Tools\x' fragments - evidence: .agentsflower/tasks/.runtime/T-335.evidence/T-335.verify-log.txt .agentsflower/tasks/.runtime/T-335.evidence/T-335.driver.py
- V-02: pass - "C:\a b\c" and /tmp/a b/c survive under '...' and "..." (incl. trailing-backslash and \" forms); $HOME, `id`, $(whoami), a;b|c&d stay literal in split_args, in env_args/tool_argv, and in the direct-exec spawn (no side-effect file created); a bare metachar element re-parsed by cmd.exe is the pre-existing .cmd exec hop the dev disclosed, not split_args - evidence: .agentsflower/tasks/.runtime/T-335.evidence/T-335.verify-log.txt
- V-03: pass - 14 quote-free fixtures (flags, Windows paths, tabs, blanks, metachars) produce output identical to str.split(); all 5 call sites pass their env name; existing AGENTFLOW_DEVIN_ARGS/-c/--effort/probe behavior tests all green (80/80) - evidence: .agentsflower/tasks/.runtime/T-335.evidence/T-335.verify-log.txt .agentsflower/tasks/.runtime/T-335.evidence/T-335.check1-test_run_task.txt
- V-04: pass - unbalanced ' or " raises ValueError naming the variable through every real caller (env_args, selected_model, selected_effort, tool_argv name AGENTFLOW_DEVIN_ARGS; resource_check names AGENTFLOW_DEVIN_PROBE); the possibly-secret value is never echoed - evidence: .agentsflower/tasks/.runtime/T-335.evidence/T-335.verify-log.txt
- V-05: pass - the committed tests execute nonzero cases: 3 malformed-quoting cases, malformed probe override, mid-token/empty-quote groups, metachar literals, unquoted identity, spawned-argv capture and a launch-refusal e2e; the mutation run proves they detect the defect - evidence: .agentsflower/tasks/.runtime/T-335.evidence/T-335.mutation-run.txt .agentsflower/tests/test_run_task.py
- V-90: pass - naive strip().split() body restored temporarily in my checkout -> all 9 new tests FAILED (failures=18, errors=1); real fix restored -> same 9 tests OK in 1.6s - evidence: .agentsflower/tasks/.runtime/T-335.evidence/T-335.mutation-run.txt .agentsflower/tasks/.runtime/T-335.evidence/T-335.mutation-restore.txt
- V-91: pass - same fixtures driven on parent cdd0683 in a disposable detached worktree: '"C:\My' 'Tools\x"' style shredding reproduced for both quote styles and both path spellings; malformed input returned silently mis-split - evidence: .agentsflower/tasks/.runtime/T-335.evidence/T-335.baseline-log.txt .agentsflower/tasks/.runtime/T-335.evidence/T-335.baseline.py
- V-92: pass - git diff --check clean; full suite green at 48d9140: 728 tests OK (skipped=6), matching the dev's reported counts - evidence: .agentsflower/tasks/.runtime/T-335.evidence/T-335.check2-full-suite.txt
- V-93: pass - real AGENTFLOW_DEVIN_ARGS string driven through the real callers into a real spawned process: env_args -> tool_argv -> run_logged -> Popen(cmd_argv) -> fake devin .cmd recorded its own argv ('C:\My Tools\x', 'a b', $HOME/`id`/$(whoami) all literal); AGENTFLOW_DEVIN_PROBE override driven through resource_check -> run_capture spawn with the same result - evidence: .agentsflower/tasks/.runtime/T-335.evidence/T-335.verify-log.txt
New defects (outside the task):
- none beyond the two the developer already disclosed, both independently reproduced: (a) a bare metachar element like a;b|c&d>e is re-parsed by cmd.exe in the pre-existing .cmd/.bat exec hop (cmd_argv), exit 255 with 'c' is not recognized - the split itself yields ONE literal element; (b) route.py's documented duplicate whitespace scan of AGENTFLOW_<TOOL>_ARGS is outside T-252's Allowed files - evidence: .agentsflower/tasks/.runtime/T-335.evidence/T-335.verify-log.txt
Cannot verify, needs:
- none
Proposed memory updates:
- none
