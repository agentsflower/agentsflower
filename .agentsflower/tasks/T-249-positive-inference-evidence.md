# T-249: Positive inference evidence (F08a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-249-positive-inference-evidence
Worktree: E:/Projects/AgentFlow/worktrees/t-249-positive-inference-evidence
Resume: none

## Goal

`resource_check` in `run_task.py` treats a probe's clean exit (empty stdout,
an echo of the command, or `--help` output exiting 0) as proof of model/API
access. A probe that produces nothing, mirrors input, or prints help text
must NOT count as usable access; a probe must produce a positive,
response-shaped answer to confirm the model actually responded. Keep the
existing failure classification (missing CLI, auth error, etc.) and the
probe's bounded timeout; do not make probes longer or remove ordinary
network timeouts.

## Read first

- `.agentsflower/tools/run_task.py` (`resource_check` near line 1258, how
  its result gates launch)
- `.agentsflower/tests/test_run_task.py` for probe fixtures

## Allowed files

- `.agentsflower/tools/run_task.py`
- `.agentsflower/tests/test_run_task.py`

## Do not touch

- `split_args` (T-252), tick.py, other tools, state files, remotes, pushes,
  deployment.
- Do not remove the probe timeout or the non-probe checks.

## Acceptance criteria

- [ ] E-01: A probe returning empty stdout with exit 0 is NOT accepted as
  access; the check reports a diagnosable non-ok result.
- [ ] E-02: A probe output that merely echoes the prompt or prints help
  text with exit 0 is NOT accepted.
- [ ] E-03: A probe returning a genuine model response is accepted and
  the check reports ok.
- [ ] E-04: Existing failure classes (CLI missing, auth failure, timeout)
  still classify as before; regression coverage executes nonzero cases for
  each acceptance row.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
