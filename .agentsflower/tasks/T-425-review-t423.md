# T-425: Review catalogue CLI defaults (review tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-423
Independent check: none
Branch: t-425-review-t423
Worktree: E:/Projects/AgentFlow/worktrees/t-425-review-t423
Resume: none
Verifies: T-423 @ 402b44bc6883ba3747c27a1079ddffcddc8c96cf

## Goal

Independently review T-423 artifact 402b44bc6883ba3747c27a1079ddffcddc8c96cf: the declared defaults are true CLI defaults (not invented); empty-Model resolution binds the declared identity through the shared check at launch and chat; undeclared defaults cannot execute silently on automated paths; catalogue edits cannot break named-model option resolution (ordering/family placement). Read the diff and code yourself.

## Read first

- `.agentsflower/tasks/T-423-catalogue-cli-defaults.md` (contract under test, Result at 402b44bc6883ba3747c27a1079ddffcddc8c96cf)
- `.agentsflower/tools/route.py` (cli_default_model, admission)
- `.agentsflower/tools/quota_groups.py` (option_for)
- `.agentsflower/tools/studio.py` (execute_chat_query)
- `.agentsflower/docs/model-options.json` (tool-named options)

## Allowed files

- `.agentsflower/tasks/.runtime/T-425.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_route.py"` (in a checkout of 402b44bc6883ba3747c27a1079ddffcddc8c96cf)

## Acceptance criteria

- R-01: [review] each tool-named catalogue entry declares the CLI's true internal default (cross-check the declared values against the catalogue/policy text and tool behavior), and the tool-named additions cannot shadow named-model options
- R-02: [review] no empty-Model execution path on a managed CLI can run an unchecked identity silently (automated refuses, manual warns+records, chat refuses; ollama's post-gate recheck unchanged)
- R-03: [review] tests genuinely exercise the resolved-default repro for launch and chat including the deactivated-default refusal
- R-04: [review] no unrelated changes beyond Allowed files; suite clean at 402b44bc6883ba3747c27a1079ddffcddc8c96cf

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_route.py"` -> pass (30 passed / 0 failed) in the detached-HEAD checkout of 402b44bc6883ba3747c27a1079ddffcddc8c96cf (clean worktree)
Additional verification run: full suite `python -m unittest discover -s .agentsflower/tests` -> 897 tests OK (6 skipped); `test_studio.py` alone -> 164 tests OK.
Criteria:
- R-01: pass - the declared defaults cross-check against repo authority rather than invention: devin "swe-2-high" matches the policy text floor ("The project floor and preference is Devin swe-2-high"), failover.py FAILOVER_TIERS default_model and the studio.py default-worker-model fallback; codex "gpt-6.1-sol" matches failover.py's codex default_model and the "Current general-purpose Codex model" option; claude "sonnet" matches the claude-sonnet-5.5 option's declared model id (the Claude Code default); agy "gemini-3.8-flash-medium" equals its own model_by_effort[default_effort="medium"]; ollama honestly declares none (runtime pick, rechecked post-gate). No shadowing: option_for resolves the named option for every shared model id (devin swe-2-high/swe-2-max -> devin-swe-2; codex gpt-6.1-sol -> codex-gpt-6.1-sol; claude sonnet -> claude-sonnet-5.5; agy claude-opus-4-6-thinking -> agy-claude-opus-4.6-thinking); each new entry sits after its family, and the "agy" flat model changes nothing (agy already first-matched via model_by_effort). Evidence: .agentsflower/tasks/.runtime/T-425.evidence/T-425.option_for_resolution.txt
- R-02: pass - automated launch on a managed CLI with an undeclared default is refused before anything starts (route.py admission returns the problem; run_task.py raises LaunchError), a --manual attempt gets a visible stderr warning persisted on the admission event via log_admission's new "warning" field (verified wiring at run_task.py:2033-2038), and an empty-model chat is refused 403 before _build_chat_argv/_chat_run runs the backend. A deactivated resolved default (swe-2-high on devin) is refused on both launch and chat. Ollama's early branch and its post-gate recheck of the concrete pick (studio.py:3976-4033, 3994) are untouched by the diff.
- R-03: pass - the five new tests genuinely execute the repro: test_cli_default_model_resolves_the_real_catalogue_defaults asserts the live catalogue values; test_admission_binds_the_real_cli_default_model runs the documented deactivated-swe-2-high repro for managed and --manual launches plus the flag-clean admit; test_admission_refuses_an_undeclared_cli_default asserts managed refusal and --manual stderr warning + recorded evidence; the two test_studio tests assert 403 with the backend never spawned (_chat_run.assert_not_called) for deactivated and undeclared defaults, and 200+reply for the flag-clean case. All 30 test_route and 164 test_studio tests pass. Evidence: .agentsflower/tasks/.runtime/T-425.evidence/T-425.check_test_route.txt, .agentsflower/tasks/.runtime/T-425.evidence/T-425.check_test_studio.txt
- R-04: pass - `git show --stat 402b44b` touches exactly .agentsflower/docs/model-options.json, tools/route.py, tools/studio.py, tests/test_route.py, tests/test_studio.py - all inside T-423's Allowed files, no unrelated changes; full suite green at the artifact (897 ran, OK, 6 skipped). Evidence: .agentsflower/tasks/.runtime/T-425.evidence/T-425.check_full_suite.txt
New defects (outside the task):
- none found. The dev's two disclosed residuals are accurate: ollama launch-side empty-Model stays platform-flag-only (chat is covered by the post-gate recheck; a launch equivalent would need run_task.py), and test_run_task.py's fixture catalogue still lacks a tool-named "devin" option, kept green by the --manual warning semantics.
Cannot verify, needs:
- (nothing)
Proposed memory updates:
- (none - the dev's "tool-named option declares the CLI's own default via flat model" convention note already covers the durable rule)
