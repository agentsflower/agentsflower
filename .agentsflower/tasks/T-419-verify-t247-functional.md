# T-419: Verify disabled-model refusal (functional tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-247
Independent check: none
Branch: t-419-verify-t247-functional
Worktree: E:/Projects/AgentFlow/worktrees/t-419-verify-t247-functional
Resume: none
Verifies: T-247 @ 952325dac1c50bfa37c91f4520456dd8ce0892f6

## Goal

Independently verify T-247 artifact 952325dac1c50bfa37c91f4520456dd8ce0892f6: disabled platform/model is refused in execute_chat_query BEFORE any external call; refusal is a visible 403 error persisted as an error-flagged history entry; enabled models still proceed. Drive real endpoint/handler tests in a checkout of 952325dac1c50bfa37c91f4520456dd8ce0892f6 - do not just re-run the developer's tests.

## Read first

- `.agentsflower/tasks/T-247-disabled-models-refused.md` (contract under test, Result at 952325dac1c50bfa37c91f4520456dd8ce0892f6)
- `.agentsflower/tools/studio.py` (execute_chat_query, maybe_persist_research_turn)
- `.agentsflower/tests/test_studio.py` (TestChatModelAdmission)

## Allowed files

- `.agentsflower/tasks/.runtime/T-419.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` (in a checkout of 952325dac1c50bfa37c91f4520456dd8ce0892f6)

## Acceptance criteria

- V-01: [functional] disabled-model and disabled-platform requests are refused 403 and every external-call backend mock (shutil.which, _chat_run/Popen, ollama adapter) is asserted uncalled - independently reproduce with your own driver
- V-02: [functional] the persisted history entry carries an error flag so a reload/re-render cannot show the refusal as a normal assistant reply
- V-03: [functional] an enabled model (swe-2-high) still dispatches and persists a normal turn
- V-04: [functional] test_studio suite passes at 952325dac1c50bfa37c91f4520456dd8ce0892f6; record pass/fail counts

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (160 passed / 0 failed, 115.5s, detached HEAD 952325da; the corrected contract line now executes verbatim)
- `python T-419.a2-driver.py` (independent driver, own scenarios) -> pass (23/23 checks)
Criteria:
- V-01: pass - own driver reproduced 403 refusals at function level (execute_chat_query) and through a real POST /api/chat on a live StudioHandler: disabled model devin/swe-2-max; disabled platforms codex (CLI), ollama (named model and the local-ollama auto-select sentinel), and devin with no model ("platform 'devin' is deactivated for this project"). shutil.which, studio._chat_run, studio.subprocess.Popen, local_adapter.chat_completion and local_adapter.select_best_coding_model were all asserted uncalled on every refusal path. evidence: .agentsflower/tasks/.runtime/T-419.evidence/T-419.a2-driver.py .agentsflower/tasks/.runtime/T-419.evidence/T-419.a2-driver-output.txt
- V-02: pass - read as: the persisted entry must carry the error flag (the mechanism that lets consumers distinguish refusals). Verified the refusal persists an assistant history turn with "error": true both on a fresh thread (persist:true) and appended onto a pre-existing thread; the flag survives a fresh load_research_thread from disk, list_research_threads, and the live GET /api/research/thread wire response. Caveat confirmed at this SHA but outside the artifact: studio.js:970-972 maps server messages to items without m.error, so a UI reload drops the flag (already disclosed in T-247 Result and known-issues 2026-11-15, owned by the studio.js cleanup scope; studio.js is outside T-247 Allowed files). evidence: .agentsflower/tasks/.runtime/T-419.evidence/T-419.a2-driver-output.txt .agentsflower/tasks/.runtime/T-419.evidence/T-419.a2-driver.py
- V-03: pass - enabled devin/swe-2-high dispatched (mocked _chat_run called exactly once), returned 200 with the backend reply, and persisted a normal assistant turn with no error key; on the same project disabled swe-2-max was still refused 403 with no backend touch. Per-(tool,model) granularity also proven: swe-2-high refused on devin but served on codex. Confirmed end-to-end over real HTTP. evidence: .agentsflower/tasks/.runtime/T-419.evidence/T-419.a2-driver-output.txt
- V-04: pass - verbatim discover command at 952325dac1c50bfa37c91f4520456dd8ce0892f6: "Ran 160 tests in 115.522s / OK" (160 passed / 0 failed). evidence: .agentsflower/tasks/.runtime/T-419.evidence/T-419.a2-check-unittest.txt
New defects (outside the task):
- none new - the studio.js error-flag drop on reload (V-02 caveat) is already disclosed in T-247's Result and known-issues (2026-11-15), assigned to the studio.js cleanup scope
Cannot verify, needs:
- none
Proposed memory updates:
- none
Notes:
- Attempt 2: re-verified the same artifact after the Checks contract line was corrected between attempts (attempt 1 had recorded the prior line unexecutable). Own evidence files carry the T-419.a2- prefix; attempt-1 evidence kept alongside. Verified in the detached checkout at 952325dac1c50bfa37c91f4520456dd8ce0892f6; worktree left clean (git status and git status --ignored empty after removing the suite-created attached_projects.json stub).
