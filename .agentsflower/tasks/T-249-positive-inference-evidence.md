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
Outcome: completed
Change: aa8ac6d on t-249-positive-inference-evidence
Files:
- .agentsflower/tools/run_task.py - the account probe (PROBE_ARGS/AGENTFLOW_<TOOL>_PROBE) now obeys the same positive-evidence rule as the model probe: probe_answer_missing() gained answer_re (None for the account probe, which asks for no particular word - any substantive output counts), and resource_check rejects silent, self-echoing or help-text exit-0 output with a denied "no positive evidence" LaunchError; built-in and operator probes alike; probe argv still never reaches diagnostics
- .agentsflower/tests/test_run_task.py - new test_account_probe_needs_positive_evidence_not_a_clean_exit covers E-05 reject/accept rows plus unchanged nonzero-exit and error-payload classes; every fake-CLI probe branch that exits 0 (auth x~20, --token, --probe-ok, codex login) now prints an answer
- .agentsflower/tests/test_scenarios.py - fake devin answers the auth and model-probe branches with "ok"
- .agentsflower/tests/test_worker_watchdog.py - same: model-probe "ok" branch echoes; auth branches echo ok
- .agentsflower/tests/test_power_guard.py - same
- .agentsflower/tests/test_launcher_lifecycle.py - the three fake-worker scripts answer auth and model-probe branches before any worker behaviour
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"` -> pass (71 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> fail (696 passed / 1 failed / 6 skipped): the single failure is test_install.py test_git_init_dry_run_creates_nothing, which attempt 1 verified fails identically on the unmodified base - untouched scope, pre-existing; all 11 fixture failures and both errors from attempt 1 are resolved
- `git diff --check` -> pass
Criteria:
- E-01: pass - empty stdout at exit 0 is denied "no positive evidence (empty)" on the account probe and "no positive answer (empty)" on the model probe; covered by the new account-probe test (rejects.empty, builtin and env argv)
- E-02: pass - a mirrored invocation -> (echo), usage/--help text -> (help) on both probes; for the model probe also an echoed prompt (echo) and answer-less output (no-answer)
- E-03: pass - "ok", "OK.", stream-json result and transcript-with-answer record modelProbe.result ok; "authenticated" and "Logged in (via Devin)." pass the account probe (verified real `devin auth status` prints substantive non-ok output, so no word is required there)
- E-04: pass - missing CLI (unavailable), hold, nonzero exit, timeout and error-payload classifications unchanged and re-executed in the new tests for both probe levels; the 45/60s probe bounds are untouched
- E-05: pass - the account-probe branch applies the rule for the built-in argv and AGENTFLOW_<TOOL>_PROBE overrides; silent/help exit 0 is denied; the fake CLIs in all four added files plus test_run_task.py print an answer for every exit-0 probe branch and the suite is green except the pre-existing install failure
- E-06: pass - the model probe still requires the requested answer word: answer_re defaults to PROBE_ANSWER_RE and only the account-probe call passes answer_re=None; test_probe_answer_missing_shapes and test_model_probe_needs_a_positive_answer_not_a_clean_exit still hold
Found, not fixed:
- test_install.py test_git_init_dry_run_creates_nothing fails on the base commit too (pre-existing, unrelated to this change)
Proposed memory updates:
- known-issues: the probe-answering fake CLIs are still duplicated per launch-test file (test_run_task, test_scenarios, test_worker_watchdog, test_power_guard, test_launcher_lifecycle); any further probe-contract change must update all copies - worth centralizing the fixture
