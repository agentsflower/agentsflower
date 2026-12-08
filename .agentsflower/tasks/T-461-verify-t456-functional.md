# T-461: Verify routing-catalog devin tie elimination (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-456
Independent check: none
Branch: t-461-verify-t456-functional
Worktree: E:/Projects/AgentFlow/worktrees/t-461-verify-t456-functional
Resume: none
Verifies: T-456 @ 89c32fd0940ec7f724d06dc041a31f1cce8a6634

## Goal

Independently verify T-456 artifact 89c32fd0940ec7f724d06dc041a31f1cce8a6634 end
to end: at every effort tier, no two routing-eligible options may resolve to the
same (tool, concrete model, effort, quota group). In a disposable checkout of
that SHA: (1) run the new invariant test and record output;
(2) discrimination: run it at the parent SHA 89c32fd^ - it must fail on the
`devin`/`devin-swe-2` tie at the high tier; (3) functional proof beyond the
unit test: build your own mini-driver (in the OS temp dir or the evidence
folder, never inside the checked tree) that calls route.py's candidate
generation (`eligibility()` and `shared_failover_candidates()`) on the real
catalog for each role x tier and prints the resolved (tool, model, tier, group)
identity of every admitted option - assert zero duplicate identities and assert
the bare `devin`/`agy` descriptors appear in `excluded` with the descriptor
reason; (4) prove the descriptor still resolves CLI defaults: run the existing
cli-default/quota-group tests or drive `quota_groups.option_for('devin', None)`
in the driver and show it still resolves swe-2-high/group devin;
(5) run the task's Checks verbatim in the checkout: the full suite must report
0 failures.

## Read first

- `.agentsflower/tasks/T-456-routing-catalog-devin-tie.md` (contract under test, Result at 89c32fd0940ec7f724d06dc041a31f1cce8a6634)
- `.agentsflower/tools/route.py` (`cli_default_reason`, `eligibility()`, `shared_failover_candidates()`, `route()` held classification)
- `.agentsflower/docs/model-options.json` (`devin` entry, `quota_groups`)
- `.agentsflower/tests/test_route.py` (`test_no_two_routing_candidates_resolve_to_the_same_identity`)

## Allowed files

- `.agentsflower/tasks/.runtime/T-461.evidence/` (evidence output only; name files `T-461.*`)

## Checks

- `python -m unittest discover -s .agentsflower/tests` (in a checkout of 89c32fd0940ec7f724d06dc041a31f1cce8a6634)

## Acceptance criteria

- V-01: [functional] `test_no_two_routing_candidates_resolve_to_the_same_identity` passes at the artifact - record the command and outcome
- V-02: [functional] discrimination: the identical test at 89c32fd^ fails on the `devin`/`devin-swe-2` same-identity tie - record both outcomes
- V-03: [functional] own driver over the real catalog shows zero duplicate resolved identities in `eligibility()`/`shared_failover_candidates()` output for every role x tier, and the bare `devin`/`agy` descriptors carry the descriptor exclusion reason - record the driver and its output
- V-04: [functional] CLI-default resolution still works: `option_for('devin', None)` (or the equivalent documented call) still resolves the devin default model/quota group and the cli-default tests pass - record output
- V-05: [functional] the full suite at the artifact reports 0 failures

## Result

<!-- Result lines: keep `evidence:` last on a line, only claimed paths after it;
     every claimed path must sit inside `.agentsflower/tasks/.runtime/T-461.evidence/`
     and be named `T-461.*`. Never put bare `N/N` tokens on an `evidence:` line. -->
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (947 ran / 0 failed, 6 skipped)
Criteria:
- V-01: pass - test_no_two_routing_candidates_resolve_to_the_same_identity runs green at the artifact (1 test, OK, 0.5s) - evidence: .agentsflower/tasks/.runtime/T-461.evidence/T-461.v01-invariant-test.txt
- V-02: pass - the identical test file in a disposable git-archive checkout of the parent fails: 'devin' unexpectedly found in eligibility()'s admitted set; the same driver on the parent tree shows 'devin' and 'devin-swe-2' both resolving to ('devin','swe-2-high','high','devin') at the high tier for developer/orchestrator/tester plus the latent agy/agy-gemini-3.8-flash tie (102 violations), artifact outcome recorded above - evidence: .agentsflower/tasks/.runtime/T-461.evidence/T-461.v02-parent-test.txt .agentsflower/tasks/.runtime/T-461.evidence/T-461.v02-driver-parent.txt
- V-03: pass - own driver over the real catalog prints every admitted option's resolved (tool, model, tier, group) per role x tier across eligibility() and shared_failover_candidates(): 0 duplicate identities at the artifact; descriptors devin, agy, codex, claude all excluded with 'the CLI's own default-model descriptor: not a routing candidate' - evidence: .agentsflower/tasks/.runtime/T-461.evidence/T-461.driver.py .agentsflower/tasks/.runtime/T-461.evidence/T-461.v03-driver-artifact.txt
- V-04: pass - option_for('devin', None) resolves name='devin' model='swe-2-high' group='devin' and cli_default_model('devin') -> 'swe-2-high' in the driver; cli-default tests 6 ran all ok, quota-group tests 21 ran all ok - evidence: .agentsflower/tasks/.runtime/T-461.evidence/T-461.v03-driver-artifact.txt .agentsflower/tasks/.runtime/T-461.evidence/T-461.v04-cli-default.txt
- V-05: pass - the full suite at the artifact reports 947 tests, 0 failures, 0 errors, 6 skipped (identical totals to the developer's recorded baseline) - evidence: .agentsflower/tasks/.runtime/T-461.evidence/T-461.v05-full-suite.txt
New defects (outside the task):
- none
Cannot verify, needs:
- none
Proposed memory updates:
- none
