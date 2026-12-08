# T-456: Eliminate the devin default-alias / devin-swe-2 structural tie in the routing catalog

Role: developer
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-455
Independent check: tester
Branch: t-456-routing-catalog-devin-tie
Worktree: E:/Projects/AgentFlow/worktrees/t-456-routing-catalog-devin-tie

## Goal

Jev repeatedly scores low-confidence on high/max-tier tasks because two catalog options resolve to the same underlying model: `devin` ("the CLI's own default model (swe-2-high): what a devin session consumes when a task names no model") and `devin-swe-2` at the high/max tier are literally the same model on the same quota group, so the assessment split is structural (~0.45/0.45 every time). This tie has already blocked T-448 (5x, cancelled), T-450 (3x, cancelled) and T-454 (2x, blocked now) - each occurrence costs a human decision cycle and stalls the pipeline. Fix the catalog (`.agentsflower/docs/model-options.json`) and/or the routing mechanism (`route.py`) so that no two routing candidates at the same tier can resolve to the same (tool, concrete model, effort) on the same quota group. The bare `devin` entry can never be a valid admitted target anyway - admission requires a recorded concrete model and its own `not_for` says so - so removing, aliasing or excluding it from candidate generation are all acceptable shapes; the design choice and its rationale must be recorded in the Result.

Human mandated this template change 2026-12-06 (questions.md, T-454 decision, option C). Release bookkeeping (CHANGELOG/VERSION/decisions) stays centralized in T-376.

## Read first

- `.agentsflower/docs/model-options.json` (`options.devin` vs `options.devin-swe-2`, `prefer`, `floor`, `recommended`, policy text)
- `.agentsflower/tools/route.py` (candidate generation, tier resolution, confidence bands, low-confidence path)
- `.agentsflower/tests/test_route.py` (existing catalog/routing coverage and fixture style)
- `.agentsflower/state/questions.md` (the 2026-12-05/2026-12-06 tie decisions, for the exact failure shape)

## Allowed files

- `.agentsflower/docs/model-options.json`
- `.agentsflower/tools/route.py`
- `.agentsflower/tests/test_route.py`
- `.agentsflower/tests/test_routing_core.py`
- `.agentsflower/tests/test_routing_scheduler.py`
- `.agentsflower/tests/test_plan_route.py`

## Do not touch

- Task files of other tasks, ledger state, `questions.md` - no per-task `Routing exception:` lines anywhere; the fix must be structural, not a workaround.
- The launch admission gate itself (assessment requirements, human-exception mechanics) - severity of admission is intended; only the candidate ambiguity is in scope.
- Everything else: other tools, state files, `CHANGELOG.md`, `.agentsflower/VERSION`, `.agentsflower/state/decisions.md`, remotes, pushes.

## Acceptance criteria

- [ ] R-01: a new regression test enforces the static catalog invariant: for every effort tier, no two distinct routing-eligible options resolve to the same (tool, concrete model, effort) on the same quota group. The test fails on the pre-fix catalog (`devin` vs `devin-swe-2` at high) and passes after - discrimination recorded in the Result.
- [ ] R-02: no dangling references: `prefer`, `floor`, `recommended` and the `policy` text reference only existing options; every surviving option keeps its documented behavior; routing tests stay green.
- [ ] R-03: the tie shape is gone structurally: on a high/max-tier requirement, the candidate set presented for assessment no longer contains two entries resolving to the same underlying model - static evidence from the catalog diff plus the invariant test. (The live re-route of T-454 is the orchestrator's follow-up, outside this task's scope.)
- [ ] R-04: no regression in the rest of the routing surface: full routing test files pass, and the full unittest suite shows no failures beyond pre-existing documented ambient flakes (identified as such on the unfixed baseline).

## Checks

- `python -m unittest discover -s .agentsflower/tests` - R-01, R-02, R-04
- `git diff --check` - hygiene

## Result
