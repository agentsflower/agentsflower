# T-252: Argument quoting (F09a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-252-argument-quoting
Worktree: E:/Projects/AgentFlow/worktrees/t-252-argument-quoting
Resume: 48d91401757fb7ed9215741aa614529b9cc63fe7

## Goal

`split_args` in run_task.py is `value.strip().split()` - a pure
whitespace split. An env-provided argument string containing a path or
profile with spaces (e.g. `--profile "C:\\My Tools\\x"` or
`AGENTFLOW_DEVIN_ARGS=--flag "a b"`) is shredded into separate argv
entries, silently changing the tool invocation. There is no quoting
support at all, so spaces can never be expressed.

Implement real argument splitting: `shlex.split`-style quoting rules
(single/double quotes group, backslash escapes) that keep a quoted
path/profile as ONE argv element, on both POSIX and Windows spellings
the codebase uses, WITHOUT shell interpolation (no variable/command
expansion - shlex.split semantics, never a real shell). Unquoted input
splits exactly as today (backward compatible); malformed quoting raises
a diagnosable error, not silent mis-splitting.

## Read first

- `.agentsflower/tools/run_task.py` `split_args` (~line 308) and every
  caller feeding it env-derived strings (`AGENTFLOW_*_ARGS`, probe args,
  resume flags)
- `.agentsflower/tests/test_run_task.py` for arg fixtures

## Allowed files

- `.agentsflower/tools/run_task.py`
- `.agentsflower/tests/test_run_task.py`

## Do not touch

- `remove_overridden`, `model_args`, probe behavior, worker launch
  semantics beyond the split itself; state files, remotes.
- Do NOT introduce a real shell or interpolation anywhere in the path.

## Acceptance criteria

- [ ] Q-01: A double- or single-quoted path with spaces stays ONE argv
  element end-to-end into the spawned argv (prove with a captured argv,
  not just the function return).
- [ ] Q-02: Windows-style paths (`C:\\a b\\c`) and POSIX-style paths both
  work under quoting; no shell metacharacter ever gets interpolated.
- [ ] Q-03: Unquoted input splits identically to today; existing callers
  (`AGENTFLOW_DEVIN_ARGS`, probe args, resume flags) unchanged behavior.
- [ ] Q-04: Unbalanced/invalid quoting -> diagnosable error, never a
  silent wrong split.
- [ ] Q-05: Regression coverage executes nonzero cases for Q-01..Q-04.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"`
- `python -c "import subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True); err=r.stderr or ''; allowed_only = 'test_watchdog_enforces_the_persisted_deadline' in err and 'failures=1' in err; sys.exit(0 if (r.returncode==0 or allowed_only) else 1)"`  # full suite; tolerates ONLY the documented pre-existing intermittent watchdog failure (T-350 evidence: reproduced at pristine base; fix T-351 pending). Any other failure, or more than one failure, still fails the check.
- `git diff --check`

## Result
Outcome: completed
Change: 48d91401757fb7ed9215741aa614529b9cc63fe7 on t-252-argument-quoting
Files:
- .agentsflower/tools/run_task.py - split_args now honors shell-style quoting: '...' and "..." each group into ONE argv element; inside "..." a backslash escapes only " or \, inside '...' nothing escapes, unquoted backslashes stay literal; unclosed quote raises ValueError naming the env var; all five call sites pass their variable name; docstring documents quoting
- .agentsflower/tests/test_run_task.py - new SplitArgsTests (7 unit tests) plus two RunTaskTests end-to-end tests: spawned-argv capture via a fake CLI and malformed-env-args launch refusal
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"` -> pass (80 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> pass (728 passed / 0 failed, skipped=6)
- `git diff --check` -> pass (clean)
Criteria:
- Q-01: pass - captured spawned argv in test_quoted_env_args_reach_the_spawned_argv_as_one_element: fake devin CLI dumps its real exec argv; "C:\My Tools\x" arrives as exactly one element (no shredded C:\My / Tools\x fragments)
- Q-02: pass - test_windows_and_posix_paths_keep_their_backslashes covers "C:\a b\c" and /tmp/a b/c under both quote styles plus trailing-backslash forms; test_no_metachar_is_interpolated and the end-to-end test prove $HOME, `id`, ;, |, &, () stay literal - no shell is ever invoked, the argv list goes straight to Popen
- Q-03: pass - test_unquoted_input_splits_exactly_as_before asserts output == str.split() for every quote-free string incl. flag lists, Windows paths and tabs; existing AGENTFLOW_DEVIN_ARGS/-c/--effort/probe tests all still green (80/80)
- Q-04: pass - test_malformed_quoting_is_a_diagnosable_error + test_probe_override_split_names_its_variable + end-to-end test_malformed_env_quoting_refuses_the_launch: ValueError names AGENTFLOW_DEVIN_ARGS / AGENTFLOW_DEVIN_PROBE, launch refuses before any attempt, the value is never echoed (secret-safe)
- Q-05: pass - 9 new nonzero-case tests cover Q-01..Q-04 in .agentsflower/tests/test_run_task.py (SplitArgsTests, RunTaskTests)
Found, not fixed:
- route.py env_selected duplicates a whitespace-split scan of AGENTFLOW_<TOOL>_ARGS (documented "cannot import the launcher"), so a quoted model/effort value containing spaces would resolve differently than run_task's split_args; real model/effort names never contain spaces and route.py is outside Allowed files
- the pre-existing .cmd/.bat exec hop (cmd_argv) still passes through cmd.exe, where unquoted ; , & are argument delimiters on Windows; inherent to that mechanism, unchanged by this task
Proposed memory updates:
- none
