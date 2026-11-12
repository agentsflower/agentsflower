# T-249: Positive inference evidence (F08a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-249-positive-inference-evidence
Worktree: E:/Projects/AgentFlow/worktrees/t-249-positive-inference-evidence
Resume: d854280dcf4b7638d2596307add1eaab499670dd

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
- `.agentsflower/tests/test_run_task.py` for probe fixtures (plus the
  four fake-CLI fixture files named in the Allowed list)

## Allowed files

- `.agentsflower/tools/run_task.py`
- `.agentsflower/tests/test_run_task.py`
- `.agentsflower/tests/test_scenarios.py`
- `.agentsflower/tests/test_worker_watchdog.py`
- `.agentsflower/tests/test_launcher_lifecycle.py`
- `.agentsflower/tests/test_power_guard.py`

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
- [ ] E-05: The account probe (`AGENTFLOW_<TOOL>_PROBE`/PROBE_ARGS branch)
  applies the same positive-evidence rule: a silent or help-text exit 0 is
  NOT access; AND the fake-CLI fixtures in the four additional test files
  are updated to print an answer for probe branches so the suite is green
  (attempt-1 Result documented the 11 fixture failures).
- [ ] E-06: The goal's positive-evidence requirement is NOT weakened -
  the model probe rule from attempt 1 still holds on top of E-05.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: blocked
Change: d854280 on t-249-positive-inference-evidence
Files:
- .agentsflower/tools/run_task.py - exit-0 output of the built-in model inference probe must now carry a positive answer: probe_answer_missing() rejects empty stdout, a mirrored prompt, usage/help text, or output without the requested word (denied LaunchError); MODEL_PROBE_PROMPT constant feeds MODEL_PROBE_ARGS and the check
- .agentsflower/tests/test_run_task.py - fake devin (x2) and fake codex answer the probe with "ok"; mocked capture returns an answer; new test_probe_answer_missing_shapes and test_model_probe_needs_a_positive_answer_not_a_clean_exit cover E-01..E-04
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"` -> pass (70 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> fail (691 passed / 11 failed / 2 errors / 6 skipped): 10 failures + 1 error are fake-CLI fixtures outside Allowed files that exit 0 with empty stdout for the model probe (test_scenarios.py x4, test_worker_watchdog.py x3, test_launcher_lifecycle.py x2F+1E, test_power_guard.py x1); test_install.py test_git_init_dry_run_creates_nothing fails identically on the unmodified base (pre-existing) and one error matches the documented Windows temp-fixture flake class
- `git diff --check` -> pass
Criteria:
- E-01: pass - empty stdout at exit 0 raises denied "no positive answer (empty)"; covered by the new regression test (rejects.empty)
- E-02: pass - echoed prompt -> (echo), argv mirror -> (no-answer), usage/--help text -> (help); all denied at exit 0
- E-03: pass - "ok", "OK.", stream-json result and a transcript echoing the prompt WITH an answer all record modelProbe.result ok
- E-04: pass - missing CLI (unavailable), hold, nonzero exit, timeout and error-payload classifications unchanged; the new test re-executes nonzero-exit and error-payload rows
Question or reason: E-01 cannot hold while fake-CLI fixtures in test_scenarios.py, test_worker_watchdog.py, test_power_guard.py and test_launcher_lifecycle.py exit 0 silently for the built-in model probe - those files are outside Allowed files. Widen Allowed files so the four fakes can print an answer (one `echo ok`-equivalent line per probe branch), or state a narrower intent (e.g. only env-override probes). The committed change is correct and green in scope; a successor can amend.
Found, not fixed:
- test_install.py test_git_init_dry_run_creates_nothing fails on the base commit too (pre-existing, unrelated to this change)
- The same positive-evidence gap still exists for the account probe (`AGENTFLOW_<TOOL>_PROBE`/PROBE_ARGS): silent exit-0 remains accepted there; not widened because criteria speak of the probe that asks the model to respond
Proposed memory updates:
- known-issues: model-probe fake CLIs are duplicated per launch-test file (test_run_task, test_scenarios, test_worker_watchdog, test_power_guard, test_launcher_lifecycle); any positive-evidence change to resource_check must update all copies - centralize the fixture or include those files in the contract scope
