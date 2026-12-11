# T-281: Stage-9 exception closed (F23b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-280
Independent check: tester
Branch: t-281-stage9-exception-closed
Worktree: E:/Projects/AgentFlow/worktrees/t-281-stage9-exception-closed
Resume: none

## Goal

The Stage 9 human launch exception must be provably inert post-Stage-9: `stage9-human-launch.py` (or its current equivalent) refuses or no-ops outside its retired window, the project-rules provision is marked closed with its audit records preserved - history kept, mechanism dead.

## Read first

- `.agentsflower/tools/` (stage9 exception launcher name in runtime)
- `.agentsflower/docs/project-rules.md` (exception provision)
- `.agentsflower/state/decisions.md` (Stage 9 exception record) reference

## Allowed files

- `.agentsflower/tools/`
- `.agentsflower/docs/project-rules.md`
- `.agentsflower/tests/`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] C-01: The exception mechanism cannot launch a worker today (prove by invocation).
- [ ] C-02: project-rules.md records the provision as closed, dated.
- [ ] C-03: Stage 9 audit/decision records remain readable (history not deleted).
- [ ] C-04: Regression coverage executes nonzero refusal cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: 7d1328add7cbc4a168f00d5eb87f3dbbb5b1e229 on t-281-stage9-exception-closed
Files:
- .agentsflower/tools/run_task.py - cmd_launch now refuses admission evidence whose `source` is not `jev`; the retired Stage 9 exception entry (`tasks/.runtime/stage9-human-launch.py`) patched `route.admission` to mint `human-exception` evidence, and that source is refused before `log_admission`, any attempt record, lease or spawn. Module docstring clause updated to match.
- .agentsflower/docs/project-rules.md - the "Temporary Stage 9 repair admission" provision is marked `Closed 2026-12-09 (T-281)`; the original provision text is kept verbatim below the closure note as the audit record.
- .agentsflower/tests/test_run_task.py - new `test_retired_stage9_exception_entry_cannot_launch` plus two driver constants: `STAGE9_HUMAN_LAUNCH` reproduces the archived entry verbatim (one flow-dir line adapted to the fixture's `.agentflow` layout) and `MANUAL_EXCEPTION_LAUNCH` exercises the same patched seam on the `--manual` path.
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (962 passed / 0 failed, 6 skipped)
- `git diff --check` -> pass
Criteria:
- C-01: pass - proved by invocation: the real archived entry `E:/Projects/AgentFlow/code/.agentsflower/tasks/.runtime/stage9-human-launch.py` was copied into this worktree's `.runtime/` and invoked against a fixture task placed fully inside its retired window (Stage 9, developer, devin, `Model: swe-2-max`, ledger `ready`). Under this commit it minted the `human-exception` evidence and was refused at the boundary: exit 1, `run_task.LaunchError: T-990: admission evidence source 'human-exception' cannot launch a worker - the human-exception path is retired`; no attempt record, lease or worker was created. Control run on the pre-change run_task.py (git stash of this file only): the identical invocation passed admission and `log_admission` recorded an `admission` event - the mechanism was live until this change (it then failed only at the unrelated model-probe env check). Fixture task, ledger row and script copy were removed afterwards; `.runtime/` is git-ignored scratch state.
- C-02: pass - `.agentsflower/docs/project-rules.md` section "Temporary Stage 9 repair admission (human, 2026-11-11)" now opens with `**Closed 2026-12-09 (T-281).**`; the provision text itself is preserved verbatim beneath the closure note.
- C-03: pass - nothing deleted: the archived entry `.agentsflower/tasks/.runtime/stage9-human-launch.py`, `.agentsflower/docs/stage9-orchestration-handoff.md` (names the entry and its usage), the 2026-11-11 records in `.agentsflower/state/decisions.md`, and 39 `T-*.route.json` route records still carry readable `human-exception` events (T-223/224/225/229/230 also keep the `admission` events proving it launched during its window). The entry's verbatim text is additionally preserved inside `.agentsflower/tests/test_run_task.py` as `STAGE9_HUMAN_LAUNCH`.
- C-04: pass - `test_retired_stage9_exception_entry_cannot_launch` executes two real refusal invocations (verbatim entry, managed; patched seam, `--manual`): nonzero exit, refusal names the `human-exception` source, `T-001.json` runtime record absent, the minted `human-exception` event persists in the route record and no `admission` event is recorded. Existing refusal coverage stays green in the same run: `test_exception_line_is_a_recorded_note_never_admission_evidence`, `test_routing_exception_never_substitutes_for_evidence`, `test_routing_exception_line_cannot_admit_without_evidence`, `test_downgrade_with_an_exception_line_is_still_refused`.
Found, not fixed:
- The archived `stage9-human-launch.py` file itself stays in the main folder's git-ignored `.runtime/` (audit record per C-03). Its patched `route.admission` still executes in its own process - it may write a `human-exception` event to the route record before the boundary refuses; that event is by-design audit data. Physical removal belongs to T-282's artifact inventory, and a rewritten harness could patch other seams - Python monkey-patching cannot be forbidden wholesale; the boundary now refuses the only evidence source that mechanism produced.
- Per AGENTS.md this tool change normally wants a CHANGELOG entry, `.agentsflower/VERSION` bump and a `decisions.md` note; none are inside this task's Allowed files - left to the Orchestrator's release bookkeeping.
Proposed memory updates:
- decisions.md candidate (2026-12-09, T-281): the Stage 9 human admission exception is closed - `run_task.cmd_launch` admits only `source: jev` evidence; the archived `stage9-human-launch.py` entry is provably inert (invocation refused); all audit records preserved. The known-issues residual disclosed by T-195/T-196 ("route.py still admits on the exception") is fully resolved.
