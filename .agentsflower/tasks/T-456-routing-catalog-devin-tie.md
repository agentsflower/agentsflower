# T-456: Eliminate the devin default-alias / devin-swe-2 structural tie in the routing catalog

Role: developer
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-455
Independent check: tester
Branch: t-456-routing-catalog-devin-tie
Worktree: E:/Projects/AgentFlow/worktrees/t-456-routing-catalog-devin-tie
Resume: 89c32fd0940ec7f724d06dc041a31f1cce8a6634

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
Outcome: completed
Change: 89c32fd on t-456-routing-catalog-devin-tie
Files:
- .agentsflower/tools/route.py - new `cli_default_reason(name, o)`: an option named exactly after its tool is the CLI's own default-model descriptor and never a routing candidate; applied in `eligibility()` (main loop and the tester-independence re-add loop), `shared_failover_candidates()`, and the `route()` held classification; module + `eligibility()` docstrings updated
- .agentsflower/docs/model-options.json - `devin.not_for` now states the entry is descriptor-only (quota/default resolution), never a routing candidate; the entry itself stays - `quota_groups.option_for`/`cli_default_model`/`default_group` resolve the CLI default through it
- .agentsflower/tests/test_route.py - new invariant test `test_no_two_routing_candidates_resolve_to_the_same_identity`; fixture option `claude` renamed `claude-x` (a name==tool entry is a descriptor, not an ordinary candidate)
- .agentsflower/tests/test_plan_route.py - fixture options renamed `codex-x`/`devin-x` for the same convention (tool fields and tool-level assertions unchanged)
Design choice and rationale (required): exclusion at candidate generation, not removal or aliasing. The tool-named entry is load-bearing - `quota_groups.option_for(<tool>, None)`, `cli_default_model` and `default_group` resolve the CLI's own default model and its quota group through it for unmodelled launches, and `quota_groups.py` is outside Allowed files, so removal would break default/hold resolution; an alias flag would duplicate the existing name==tool convention. Exclusion keeps the descriptor's documented behavior while removing the ambiguous twin from everything Jev prices - and generalizes to the latent `agy`/`agy-gemini-3.8-flash` tie the same way.
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (947 ran / 0 failed, 6 skipped)
- `git diff --check` -> pass
Criteria:
- R-01: pass - the new test asserts, per role (developer/tester/orchestrator) x every EFFORT_ORDER tier, that no two `eligibility()`-admitted options share (tool, resolved model, resolved tier, quota_group), and enforces the same invariant over `shared_failover_candidates()`. Discrimination: pre-fix it fails at the first assertion ('devin' in eligible) and a resolution scan on the unfixed code prints 9 ties - `devin` vs `devin-swe-2` -> ('devin','swe-2-high','high','devin') for all three roles, plus `agy` vs `agy-gemini-3.8-flash` at low/medium/high for developer/tester; post-fix the identical scan prints 0 ties and the test passes
- R-02: pass - `prefer`/`floor`/`recommended`/`policy` are unchanged and reference only existing options; the bare descriptors keep their documented behavior (cli_default_model still resolves swe-2-high / gpt-6.1-sol / sonnet / gemini-3.8-flash-medium per the unchanged `test_cli_default_model_resolves_the_real_catalogue_defaults`); admission/`backup_ok` paths are untouched and green
- R-03: pass - the candidate set Jev prices is built only from `eligibility()`, whose output no longer contains `devin`/`agy` (excluded reason: "the CLI's own default-model descriptor: not a routing candidate"); at a high-tier requirement the set holds exactly one swe-2-high resolver (`devin-swe-2`) and at max `devin-swe-2` alone resolves swe-2-max. Static evidence: the `.agentsflower/tools/route.py` exclusion diff, the `.agentsflower/docs/model-options.json` `not_for` diff, and the invariant test above
- R-04: pass - all four routing test files green (85 tests) and the full suite reports 947 ran / 0 failed / 6 skipped on this box; the only documented ambient flake (dashboard demo golden TZ) was fixed by T-455 and did not recur
Found, not fixed:
- the identical `agy`/`agy-gemini-3.8-flash` tie existed at low/medium/high; it is removed by the same exclusion (in scope: the invariant forbids any same-identity pair, not just devin's)
- the `codex`/`claude` tool-named descriptors are excluded as candidates too (both were already `until`-expired); unmodelled launches still resolve defaults through them
- untracked `graft/` index directory sits in the worktree (tooling artifact, outside Allowed files; left out of the commit)
Proposed memory updates:
- decisions: T-456 chose exclusion (name==tool convention) over removal/aliasing because quota_groups resolves CLI defaults and quota groups through the tool-named entry; the fix also covers `agy`/`agy-gemini-3.8-flash`. After merge the Orchestrator can re-route T-454 per questions.md 2026-12-06

Orchestrator recovery note (2026-12-08, added below Result for the resumed attempt): verify #1 failed ONLY on an evidence-scope formality - criterion R-03's line "Static evidence: the route.py exclusion diff, ..." claims bare `route.py`, which the evidence parser reads as a path outside Allowed files. Fix the citation to the canonical in-scope form (`.agentsflower/tools/route.py`); scan the other criterion lines the same way - after an `evidence:` marker every path-looking token must be an Allowed-file path or this task's `.runtime/T-456.*` file. Change no verdicts, no code, no commit; the artifact 89c32fd is complete and verified otherwise. Amend only your Result text and end the attempt.
