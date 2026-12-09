# T-464: Verify live-devin catalog refresh (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-460
Independent check: none
Branch: t-464-verify-t460-functional
Worktree: E:/Projects/AgentFlow/worktrees/t-464-verify-t460-functional
Resume: none
Verifies: T-460 @ ed65a7230a2c175836552401f4ee620554d3d4f6

## Goal

Independently verify T-460 artifact ed65a7230a2c175836552401f4ee620554d3d4f6 end
to end: the routing catalog now mirrors the live Devin model list (57 families),
encodes free/paid cost, excludes every non-devin CLI option, and keeps the
T-456 dedup invariant. In a disposable checkout of that SHA: (1) run the new
LiveCatalogConsistencyTests and record output; (2) discrimination: run them at
the parent SHA ed65a72^ - they must fail on the stale catalog; (3) functional
proof beyond the unit tests: build your own mini-driver (OS temp dir or the
evidence folder, never inside the checked tree) that calls route.py's
`eligibility()`/`shared_failover_candidates()` on the real catalog for every
role x tier and asserts (a) zero non-devin options in candidates, (b) the bare
`devin`/`agy` descriptors carry the descriptor exclusion, (c) zero duplicate
(tool, model, tier, group) identities, (d) `floor` resolves to an existing
eligible swe-2.1 option, (e) the `cost` fact reaches Jev criterion inputs;
(4) confirm the exact free set equals the human's 2026-12-08 tier
(swe-2.1 high/max + swe-2-flash high/max free, plus the free options the
Result enumerates - record any discrepancy); (5) run the task's Checks verbatim
in the checkout: the full suite must report 0 failures.

## Read first

- `.agentsflower/tasks/T-460-catalog-live-devin-refresh.md` (contract under test, Result at ed65a7230a2c175836552401f4ee620554d3d4f6)
- `.agentsflower/docs/model-options.json` (the refreshed catalog: 83 devin options, `cost`, `until` exclusions, floor/prefer/recommended)
- `.agentsflower/tools/route.py` (`eligibility()`, `criterion()`, `shared_failover_candidates()`, cost fact path)
- `.agentsflower/tests/test_route.py` (`LiveCatalogConsistencyTests`, `LIVE_DEVIN_CATALOG` fixture)
- `.agentsflower/docs/project-rules.md` (the 2026-12-08 Devin-only amendment)

## Allowed files

- `.agentsflower/tasks/.runtime/T-464.evidence/` (evidence output only; name files `T-464.*`)

## Checks

- `python -m unittest discover -s .agentsflower/tests` (in a checkout of ed65a7230a2c175836552401f4ee620554d3d4f6)

## Acceptance criteria

- V-01: [functional] `LiveCatalogConsistencyTests` (8 tests) pass at the artifact - record command and outcome
- V-02: [functional] discrimination: the identical tests at ed65a72^ fail on the pre-refresh catalog - record both outcomes
- V-03: [functional] own driver over the real catalog: zero non-devin options and zero duplicate resolved identities in `eligibility()`/`shared_failover_candidates()` for every role x tier; descriptors excluded with the descriptor reason - record driver and output
- V-04: [functional] `floor` resolves to an eligible swe-2.1 option at high; `prefer`/`recommended` contain only existing eligible devin options - record output
- V-05: [functional] the free set and `cost` propagation match the human's 2026-12-08 tier: every devin option carries `cost`, the free set is exactly the documented one, and `cost` reaches Jev criterion inputs - record output
- V-06: [functional] the full suite at the artifact reports 0 failures

## Result

<!-- Result lines: keep `evidence:` last on a line, only claimed paths after it;
     every claimed path must sit inside `.agentsflower/tasks/.runtime/T-464.evidence/`
     and be named `T-464.*`. Never put bare `N/N` tokens on an `evidence:` line. -->
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (959 tests ran, 0 failed, 6 skipped) at ed65a7230a2c175836552401f4ee620554d3d4f6 in a clean detached checkout (worktree untouched after the run); evidence: .agentsflower/tasks/.runtime/T-464.evidence/T-464.full-suite-at-artifact.txt
Criteria:
- V-01: pass - `cd .agentsflower/tests && python -m unittest test_route.LiveCatalogConsistencyTests -v` at the artifact: 8 tests ran, all ok in 0.091s; evidence: .agentsflower/tasks/.runtime/T-464.evidence/T-464.live-tests-at-artifact.txt
- V-02: pass - the identical test class at parent ff5228cbe2824c8c3d55310910891ba0031ad012 (OS-temp `git archive` extraction, artifact test_route.py overlaid; route.py is byte-identical across the two SHAs per diff --stat) reported FAILED (failures=6, errors=2), matching the developer claim; all failures are stale-catalog assertions (missing swe-2.1 ids incl. dead `kimi-k3-medium`, no cost fields, agy options still eligible, old floor/prefer/recommended), not harness errors; evidence: .agentsflower/tasks/.runtime/T-464.evidence/T-464.live-tests-at-parent.txt
- V-03: pass - own driver outside the checked tree ran eligibility() and shared_failover_candidates() on the real catalog for roles developer/tester/orchestrator/deployer x tiers low..ultra (plus tester with avoid_tool=devin): 0 non-devin candidates, 0 non-devin eligible, every non-devin option present in `excluded`, descriptors `devin`/`agy`/`codex`/`claude` carry "the CLI's own default-model descriptor: not a routing candidate", 0 duplicate (tool, model, tier, quota_group) resolved identities - 0 failures over 176 checks; evidence: .agentsflower/tasks/.runtime/T-464.evidence/T-464.driver.py .agentsflower/tasks/.runtime/T-464.evidence/T-464.driver-output.txt
- V-04: pass - floor is {"option": "devin-swe-2.1", "effort": "high"} and resolves_requirement yields model swe-2-1-high at tier high; the option is statically eligible for every routed role (developer/tester/orchestrator - deployer is -Manual-only and no option carries a deployer role, identical in the parent catalog, so not a regression); prefer == ["devin"]; all 7 recommended tiers (low/medium/high/xhigh/max/ultra/default) name only existing, statically eligible devin options; evidence: .agentsflower/tasks/.runtime/T-464.evidence/T-464.driver-output.txt
- V-05: pass - all 83 devin options carry `cost`; the free set is exactly [devin, devin-swe-2, devin-swe-2-flash, devin-swe-2.1] and every non-fusion uid of those four is tagged Free in the captured live fixture (covers the human's 2026-12-08 free uids swe-2-1-high/max and swe-2-flash-high/max, plus the swe-2 medium/high/max free options the Result enumerates - no discrepancy); `cost` reaches Jev inputs: criterion() mirrors each option's cost and questions() emits it in every eligible option's criteria; evidence: .agentsflower/tasks/.runtime/T-464.evidence/T-464.driver-output.txt
- V-06: pass - the verbatim Checks command at the artifact reported Ran 959 tests, OK (skipped=6), 0 failures; evidence: .agentsflower/tasks/.runtime/T-464.evidence/T-464.full-suite-at-artifact.txt
New defects (outside the task):
- none - the only surprise, no option being eligible for role deployer, is pre-existing parent behavior consistent with deployers running -Manual (never model-routed)
Cannot verify, needs:
- nothing
Proposed memory updates:
- none
