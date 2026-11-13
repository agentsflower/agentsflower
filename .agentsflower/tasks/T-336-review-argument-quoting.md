# T-336: Review argument quoting (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-252 @ 48d91401757fb7ed9215741aa614529b9cc63fe7
Independent check: none - independent reviewer

## Goal

Independent code review of T-252's artifact at the exact SHA `48d91401757fb7ed9215741aa614529b9cc63fe7` in a
fresh detached checkout. This is REVIEW, not functional testing: read the
diff closely and judge scope fidelity, regression coverage quality, and
hidden behavior. Report findings; do not modify anything.

## Acceptance criteria

- [ ] R-01: Scope fidelity - only `.agentsflower/tools/run_task.py`
  and `.agentsflower/tests/test_run_task.py` changed; nothing else.
- [ ] R-02: No weakened or deleted tests; new coverage asserts real
  argv semantics (element counts, literal contents, error paths), not
  just shapes.
- [ ] R-03: The splitter is correct for the stated defect - quoting
  rules verified against the implementation, not assumed; no real
  shell or interpolation introduced anywhere in the path (inspect the
  code for os.system/subprocess shell=True/sh interpolation).
- [ ] R-04: Error handling preserved: malformed input raises a
  diagnosable error; existing callers' unquoted behavior identical;
  failure shapes unchanged.
- [ ] R-05: No hidden behavior: no unrelated edits, no debug
  leftovers, no commented-out logic, no new network/destructive calls.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"` -> pass (80 passed / 0 failed)
- `git diff --check` -> pass (clean)
Criteria:
- R-01: pass - `git show 48d9140 --numstat` lists exactly 2 files: run_task.py +51/-9 and test_run_task.py +131/-0, both inside T-252's Allowed files; nothing else changed. evidence: .agentsflower/tasks/.runtime/T-336.evidence/T-336.diff-stat.txt
- R-02: pass - test file is +131/-0, so zero lines removed or weakened; new SplitArgsTests (7 unit tests) plus 2 RunTaskTests end-to-end tests assert literal argv contents (`worker[i+1] == "C:\My Tools\x"`, exact list equality), element counts (`len(calls) == 1`), anti-shredding (`assertNotIn "C:\My"`), and error paths (message names the env var, secret not echoed, attempts == [] before launch); spawned argv is captured through a fake CLI, so argv semantics are proven, not just shapes. evidence: .agentsflower/tasks/.runtime/T-336.evidence/T-336.unittest-test_run_task.txt
- R-03: pass - splitter verified against the implementation and independently probed: '...' and "..." each group one element, inside "..." backslash escapes only " or \\, inside '...' nothing escapes, unquoted backslash stays literal (a deliberate documented deviation from POSIX shlex required by Q-03); 3000 random quote-free inputs all equal str.split(); $, `, ;, |, &, () stay literal; no os.system/shell=True/os.popen anywhere in run_task.py and argv reaches subprocess.Popen as a list. Read of "introduced": the pre-existing cmd_argv .cmd/cmd.exe hop is untouched by this commit and already disclosed in T-252's "Found, not fixed". evidence: .agentsflower/tasks/.runtime/T-336.evidence/T-336.split-args-probe.txt
- R-04: pass - malformed quoting raises ValueError naming the env variable and never echoes the value (verified: 's3cr3t' and 'open' absent from the message); all 5 split_args call sites pass a name (selected_model, selected_effort, env_args, resource_check probe -> AGENTFLOW_<TOOL>_PROBE, cmd_launch toolArgsHash); end-to-end test proves a malformed AGENTFLOW_DEVIN_ARGS refuses the launch nonzero before any attempt is created; unquoted behavior identical (3000-case parity probe plus test_unquoted_input_splits_exactly_as_before). Note: a stray unmatched apostrophe (e.g. don't) now refuses launch as malformed quoting - this is the Q-04 contract, diagnosable, not a silent mis-split. evidence: .agentsflower/tasks/.runtime/T-336.evidence/T-336.split-args-probe.txt, .agentsflower/tasks/.runtime/T-336.evidence/T-336.unittest-test_run_task.txt
- R-05: pass - no unrelated edits (the env-var docstring lines document the new quoting itself), no debug leftovers, no commented-out logic, no new imports in the tool, no new network or destructive calls; additions are only the splitter, named call sites and tests. Worktree stayed clean throughout. evidence: .agentsflower/tasks/.runtime/T-336.evidence/T-336.diff-stat.txt, .agentsflower/tasks/.runtime/T-336.evidence/T-336.worktree-status.txt
New defects (outside the task):
- none found by this review; the two items in T-252's "Found, not fixed" (route.py's duplicated whitespace-split scan of AGENTFLOW_<TOOL>_ARGS; the pre-existing .cmd/cmd.exe exec hop) are real but outside T-252's Allowed files, unchanged by 48d9140, and already disclosed rather than hidden
Cannot verify, needs:
- nothing
Proposed memory updates:
- none
