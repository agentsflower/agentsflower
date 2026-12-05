# T-247: Disabled models refused in chat (F07b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-246
Independent check: tester
Branch: t-247-disabled-models-refused
Worktree: E:/Projects/AgentFlow/worktrees/t-247-disabled-models-refused
Resume: none

## Goal

`execute_chat_query` must refuse a disabled platform/model BEFORE issuing any external call - the refusal must be a visible error in history/UI, not a silent fallback to another model.

## Read first

- `.agentsflower/tools/studio.py` (`execute_chat_query` model selection)
- `.agentsflower/tools/route.py` (supported/admission reference)
- `.agentsflower/tests/test_studio.py`

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] R-01: Disabled model request refuses before any external call (prove no subprocess/
  HTTP issued).
- [ ] R-02: Refusal is recorded as an error in chat history, not success or silent substitution.
- [ ] R-03: Enabled models proceed normally.
- [ ] R-04: Regression coverage executes nonzero refusal cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: 952325d on t-247-disabled-models-refused
Files:
- .agentsflower/tools/studio.py - execute_chat_query refuses a deactivated platform/model via project_model_allowed before the ollama adapter or CLI subprocess; maybe_persist_research_turn gains an error flag so refusals persist as error entries
- .agentsflower/tests/test_studio.py - new TestChatModelAdmission: disabled model/platform refusals with backend mocks asserted uncalled, error-flagged history entry, enabled model proceeds
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (880 passed / 0 failed, 6 skipped)
- `git diff --check` -> pass
Criteria:
- R-01: pass - the admission check in execute_chat_query (.agentsflower/tools/studio.py) precedes shutil.which, _chat_run/subprocess.Popen and the local_adapter HTTP calls; tests assert all four mocks uncalled on refusals
- R-02: pass - the refusal returns 403 {"ok": False, "error": "... deactivated for this project"} and persists the turn as an assistant entry flagged "error": true in the thread record, not a success reply or substituted model
- R-03: pass - enabled model swe-2-high still dispatches to _chat_run and persists a normal assistant turn (test_enabled_model_proceeds_normally)
- R-04: pass - three new tests in TestChatModelAdmission (.agentsflower/tests/test_studio.py) execute disabled-model, disabled-platform (CLI and ollama) and enabled-model cases
Found, not fixed:
- The studio.js reload path drops the persisted "error" flag when rebuilding thread items, so a persisted refusal replays as a normal assistant bubble and re-enters later prompt bodies; that file is outside Allowed files
Proposed memory updates:
- For T-248: chat admission now runs project_model_allowed(load_project_state(root), tool, model) at the execute_chat_query entry - the shared check to unify with launch and routing
