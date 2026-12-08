# T-462: Review routing-catalog devin tie elimination (review tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-456
Independent check: none
Branch: t-462-review-t456
Worktree: E:/Projects/AgentFlow/worktrees/t-462-review-t456
Resume: none
Verifies: T-456 @ 89c32fd0940ec7f724d06dc041a31f1cce8a6634

## Goal

Independently review T-456 artifact 89c32fd0940ec7f724d06dc041a31f1cce8a6634 by
checklist in a disposable checkout: (1) `git show
89c32fd0940ec7f724d06dc041a31f1cce8a6634` - every changed file sits inside the
task's Allowed files (route.py, model-options.json, test_route.py,
test_plan_route.py); (2) the exclusion is applied at every candidate-generation
surface Jev or failover pricing can reach: `eligibility()` main loop AND its
tester-independence re-add loop, `shared_failover_candidates()`, and the
`route()` held classification - a descriptor reachable through any un-patched
surface is a defect; (3) the `devin`/`agy`/`codex`/`claude` descriptors remain
load-bearing for default/quota resolution: `cli_default_model`,
`quota_groups.option_for`, `default_group` still resolve through them and their
tests are unchanged-green; (4) test fixture renames (claude-x/codex-x/devin-x)
touch option names only - tool fields and tool-level assertions unchanged;
(5) `prefer`/`floor`/`recommended`/policy text reference only existing options
and carry no dangling reference to a now-excluded candidate; (6) run the
task's Checks in the checkout and record results.

## Read first

- `.agentsflower/tasks/T-456-routing-catalog-devin-tie.md` (contract under test, Result at 89c32fd0940ec7f724d06dc041a31f1cce8a6634)
- `.agentsflower/tools/route.py` (the diff under review: `cli_default_reason` and its call sites)
- `.agentsflower/docs/model-options.json` (the `devin` entry's `not_for`, `quota_groups`)
- `.agentsflower/tools/quota_groups.py` (what resolves through the tool-named descriptor)

## Allowed files

- `.agentsflower/tasks/.runtime/T-462.evidence/` (evidence output only; name files `T-462.*`)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_r*.py"` (in a checkout of 89c32fd0940ec7f724d06dc041a31f1cce8a6634)

## Acceptance criteria

- R-01: [review] the diff stays inside Allowed files; no admission-gate, human-exception or launch-path code changed; no `Routing exception:` lines introduced anywhere
- R-02: [review] `cli_default_reason` (or equivalent) is applied at every surface that can feed Jev candidates or failover pricing - enumerate the call sites and show none is missed
- R-03: [review] descriptor behavior preserved: CLI default model and quota-group resolution still work through the tool-named entries and their tests are untouched/green
- R-04: [review] no dangling references: `prefer`/`floor`/`recommended`/policy resolve only to existing options; fixture renames changed option names only, never tool fields
- R-05: [review] the fix is discriminating: the invariant test fails pre-fix and passes at the artifact (cross-check the developer's recorded discrimination or reproduce it)

## Result

<!-- Result lines: keep `evidence:` last on a line, only claimed paths after it;
     every claimed path must sit inside `.agentsflower/tasks/.runtime/T-462.evidence/`
     and be named `T-462.*`. Never put bare `N/N` tokens on an `evidence:` line. -->
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_r*.py"` -> pass (184 ran / 0 failed, OK) in the detached checkout at 89c32fd - evidence: .agentsflower/tasks/.runtime/T-462.evidence/T-462.checks-test-r.txt
Criteria:
- R-01: pass - `git show 89c32fd` changes exactly four files (route.py, model-options.json, test_route.py, test_plan_route.py), all inside T-456's Allowed files; no admission-gate/human-exception/launch-path code touched (gate.py, run_task.py, tick.py unchanged); the diff adds zero `Routing exception` lines and `git diff --check` is clean - evidence: .agentsflower/tasks/.runtime/T-462.evidence/T-462.diff-scope.txt
- R-02: pass - `cli_default_reason(name, o)` (name==tool => "the CLI's own default-model descriptor: not a routing candidate") is applied at every candidate-generation surface: `eligibility()` main loop (route.py:240), `eligibility()` tester-independence re-add loop (route.py:247, `if name in eligible or cli_default_reason(name, o): continue`), `shared_failover_candidates()` (route.py:367-369), and the `route()` held classification (route.py:690-692). Every other surface delegates: `available()` -> eligibility (route.py:262), `plan_route.recommend` -> eligibility (plan_route.py:391), `failover.py` -> shared_failover_candidates (failover.py:178), `route()` candidates are built only from `eligible` (route.py:669-672); `questions()`/`admission_order()` only format/order already-filtered sets; `admission()`/`backup_ok`/`identity_problems` resolve identities via `quota_groups.option_for`, not candidate generation; plan_route.py:253's option loop is a pricing lookup by model name and studio.py:2841's is a display list - neither produces candidates. No un-patched surface found.
- R-03: pass - descriptor path untouched and still load-bearing: `cli_default_model` (route.py:220-226) resolves through `quota_groups.option_for(tool, None)` -> `opts[tool]`; `default_group` reads `opts.get(tool)["quota_group"]` (quota_groups.py:33-49); the `devin` entry keeps `tool/model/quota_group` fields (only `not_for` text changed). Tests covering it (`test_cli_default_model_resolves_the_real_catalogue_defaults`, `test_admission_binds_the_resolved_cli_default_model`, `test_admission_binds_the_real_cli_default_model`, `test_admission_refuses_an_undeclared_cli_default` in test_route.py) are not in the diff's hunks and ran green under the Checks pattern - evidence: .agentsflower/tasks/.runtime/T-462.evidence/T-462.checks-test-r.txt
- R-04: pass - `prefer: ["devin"]` lists tool names (admission_order keys on `o["tool"]`, so it still ranks all concrete devin options); `floor.option: devin-swe-2` exists; verified programmatically that every `recommended` tier list resolves to existing options; `policy` text names only tools/models, no removed option ids. Fixture renames (claude->claude-x in test_route.py; codex->codex-x, devin->devin-x in test_plan_route.py) change option keys only - every renamed entry keeps `"tool": "<tool>"` and tool-level assertions are unchanged.
- R-05: pass - reproduced: extracted `git archive 89c32fd^` into a temp tree, overlaid the post-fix test_route.py, ran `test_no_two_routing_candidates_resolve_to_the_same_identity` -> FAIL with "AssertionError: 'devin' unexpectedly found in {...eligible...}"; the same test passes at the artifact (part of the green 184-test Checks run) - evidence: .agentsflower/tasks/.runtime/T-462.evidence/T-462.prefix-discrimination.txt
New defects (outside the task):
- none
Cannot verify, needs:
- nothing - all checks ran locally on the artifact checkout
Proposed memory updates:
- none beyond what T-456's Result already proposes (the exclusion design and the agy twin it also removes)
