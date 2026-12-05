# T-423: Catalogue-declared CLI default models

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-248
Independent check: tester
Branch: t-423-catalogue-cli-defaults
Worktree: E:/Projects/AgentFlow/worktrees/t-423-catalogue-cli-defaults
Resume: none

## Goal

Empty-Model launches and chats must resolve to a NAMEABLE identity so the unified
admission policy (T-248) can check it. Today `cli_default_model()` returns '' for
every managed CLI because the catalogue has no tool-named option declaring 'model'
('agy' declares only model_by_effort); a flag-deactivated model equal to a CLI's
internal default can then execute unadmitted (T-422 R-02 residual).

Declare each managed CLI's true default model in the catalogue so empty-Model
paths bind a real, checkable identity. Where a CLI's real default cannot be
honestly declared, refuse rather than guess: empty-Model execution on that tool
must not silently run an unadmitted model.

## Read first

- `.agentsflower/tasks/T-248-unified-model-admission.md` (policy being completed)
- `.agentsflower/tools/route.py` (cli_default_model, project_model_admission)
- `.agentsflower/tools/quota_groups.py` (option_for(tool, None) -> opts[tool])
- `.agentsflower/tools/studio.py` (post-gate resolved-model rechecks)
- `.agentsflower/docs/model-options.json` (catalogue: options named <tool>-<model>;
  only 'agy' is tool-named and carries no flat 'model')
- `.agentsflower/tests/test_route.py`, `test_studio.py`

## Allowed files

- `.agentsflower/docs/model-options.json`
- `.agentsflower/tools/route.py`
- `.agentsflower/tools/studio.py`
- `.agentsflower/tools/quota_groups.py`
- `.agentsflower/tests/test_route.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] C-01: every managed CLI platform (devin, claude, codex, agy, ollama where a real default exists) has a tool-named catalogue option whose declared 'model' equals the CLI's true internal default, so cli_default_model() returns a real model id for it.
- [ ] C-02: an empty-Model launch or chat request resolves through cli_default_model() to a named model and is refused when that model is flag-deactivated (the documented repro: deactivate 'swe-2-high' on devin, launch `Tool: devin` with empty Model line -> refused, not admitted).
- [ ] C-03: a managed CLI whose true default genuinely cannot be declared produces a visible refusal/warning on empty-Model execution paths rather than silently running an unchecked identity; allowed defaults keep working unchanged.
- [ ] C-04: nonzero regression coverage executes the resolved-default admission cases for launch and chat.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: 402b44b on t-423-catalogue-cli-defaults
Files:
- .agentsflower/docs/model-options.json - tool-named options now declare each managed CLI's true internal default: "devin" (model swe-2-high, tier high, quota_group devin), "codex" (gpt-6.1-sol, tier high, same until window and codex group), "claude" (sonnet, tier medium, same until window and claude group), and a flat "model": "gemini-3.8-flash-medium" added to the existing "agy" tool-named option (its medium default_effort model); each entry placed after its family so option_for(tool, named_model) resolution is unchanged; no "ollama" entry added - a local runtime has no honest static default
- .agentsflower/tools/route.py - admission() now treats an unresolvable empty Model line as an unchecked identity instead of silently applying only the platform flag: for a managed CLI launch (tool in CLI_TOOLS) it refuses visibly ("the catalogue declares no default model ... name the model in the Task File"); for a --manual attempt (tool=None, the human's own session) it emits a visible stderr warning and records "warning" on the admission event via log_admission - the policy still binds the resolved default on every path when one is declared
- .agentsflower/tools/studio.py - execute_chat_query: an empty-model CLI chat whose tool-named option declares no 'model' is refused 403 ("no default model declared ... name a model") before the backend is spawned, instead of silently omitting --model and letting an unchecked identity execute; the ollama branch is untouched (its auto-picked concrete model is already rechecked)
- .agentsflower/tests/test_route.py - test_cli_default_model_resolves_the_real_catalogue_defaults (C-01 on the live catalogue), test_admission_binds_the_real_cli_default_model (C-02: the documented repro - devin empty Model + deactivated swe-2-high refused for managed and --manual launches; flag-clean admits), test_admission_refuses_an_undeclared_cli_default (C-03: managed launch refused, --manual warned + recorded)
- .agentsflower/tests/test_studio.py - test_chat_resolved_default_comes_from_the_real_catalogue (C-01/C-02/C-04: empty-model devin chat resolves swe-2-high, refused 403 deactivated, admitted and executed flag-clean), test_chat_refuses_an_undeclared_cli_default (C-03: 403 before the backend runs)
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (891 passed / 0 failed, 6 skipped; ran 897 tests)
- `git diff --check` -> pass
Criteria:
- C-01: pass - live catalogue: cli_default_model("devin")=="swe-2-high", ("codex")=="gpt-6.1-sol", ("claude")=="sonnet", ("agy")=="gemini-3.8-flash-medium"; ollama intentionally returns '' (no honest static default; its chat path rechecks the concrete pick). Evidence: the tool-named catalogue entries for devin, codex, claude and agy in the model options file, plus test_cli_default_model_resolves_the_real_catalogue_defaults
- C-02: pass - the documented repro executes: Tool: devin + empty Model + project flags deactivating swe-2-high -> admission() resolves the declared default and refuses it for both managed and --manual launches ("model 'swe-2-high' on 'devin' is deactivated"); the same resolution+refusal runs for chat (403 before spawn); flag-clean flags admit and run unchanged. Evidence: test_admission_binds_the_real_cli_default_model, test_chat_resolved_default_comes_from_the_real_catalogue
- C-03: pass - an empty-Model path that cannot resolve a declared default never runs unchecked silently: managed CLI launch refuses (a tool-named option missing 'model' now fails where identity_problems' tier check would pass it; an absent option was already refused); --manual attempt emits a visible stderr warning and records it on the admission event (the human's own session is flagged, not blocked); Studio chat refuses 403. Allowed defaults keep working unchanged (flag-clean halves of the new tests, 897-test suite green). Evidence: test_admission_refuses_an_undeclared_cli_default, test_chat_refuses_an_undeclared_cli_default
- C-04: pass - five new tests execute the resolved-default cases for launch (route.admission: deactivated resolved default refused on managed + --manual, undeclared refused/warned) and chat (POST /api/chat: deactivated resolved default 403, undeclared 403, flag-clean executes)
Found, not fixed:
- ollama empty-model paths can still only be platform-checked: a local runtime's default is resolved at run time, so no honest catalogue 'model' exists by construction - studio's post-gate recheck of the concrete pick covers chat; a launch-side equivalent would need run_task.py (outside Allowed files)
- test_launcher_lifecycle.test_dispatch_grant_becomes_worker_lease flaked once during a full-suite run (attempt stayed 'running' past the 20 s poll under load; passed standalone in 3.7 s, file untouched by this change - Windows process-timing flake, not related)
- run_task.py's RoutingAdmissionTests fixture catalogue (test_run_task.py, outside Allowed files) deliberately lacks a tool-named "devin" option (T-076 era); the --manual warning semantics keeps it green - if --manual empty-Model launches should refuse rather than warn, that fixture needs "devin": {"model": "swe-2-high"} added by a follow-up with test_run_task.py in scope
Proposed memory updates:
- model-options.json convention: the option named exactly after a managed CLI declares the CLI's own default via flat "model" - cli_default_model(), admission(), studio chat and quota group_for(tool, None) all resolve through it; when adding a managed CLI, declare its tool-named default or empty-Model launches refuse
