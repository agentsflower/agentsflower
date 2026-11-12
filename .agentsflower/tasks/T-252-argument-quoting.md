# T-252: Argument quoting (F09a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-252-argument-quoting
Worktree: E:/Projects/AgentFlow/worktrees/t-252-argument-quoting
Resume: none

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
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
