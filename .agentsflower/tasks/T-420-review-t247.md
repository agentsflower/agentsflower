# T-420: Review disabled-model refusal (review tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-247
Independent check: none
Branch: t-420-review-t247
Worktree: E:/Projects/AgentFlow/worktrees/t-420-review-t247
Resume: none
Verifies: T-247 @ 952325dac1c50bfa37c91f4520456dd8ce0892f6

## Goal

Independently review T-247 artifact 952325dac1c50bfa37c91f4520456dd8ce0892f6: the admission check is ordered before ALL external call paths (CLI probe, subprocess, ollama adapter); the refusal status/shape and persisted error flag match the contract; no silent fallback or model substitution is possible; test coverage is real. Read the diff and code yourself.

## Read first

- `.agentsflower/tasks/T-247-disabled-models-refused.md` (contract under test, Result at 952325dac1c50bfa37c91f4520456dd8ce0892f6)
- `.agentsflower/tools/studio.py` (execute_chat_query, maybe_persist_research_turn)
- `.agentsflower/tests/test_studio.py` (TestChatModelAdmission)

## Allowed files

- `.agentsflower/tasks/.runtime/T-420.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` (in a checkout of 952325dac1c50bfa37c91f4520456dd8ce0892f6)

## Acceptance criteria

- R-01: [review] admission precedes every model-backend external path enumerated in T-247 (shutil.which, _chat_run/Popen, local_adapter select_best_coding_model/chat_completion). Prompt-assembly helpers that run earlier (e.g. format_chat_prompt issuing local read-only git calls for T-NNN threads) are out of scope here - that ordering nuance is deferred to T-248 admission unification
- R-02: [review] refusal returns a real error response and persists the turn flagged error; no success reply or substituted model
- R-03: [review] new tests genuinely exercise disabled-model, disabled-platform and enabled-model paths (mocks asserted uncalled/called)
- R-04: [review] no unrelated changes beyond Allowed files; suite clean at 952325dac1c50bfa37c91f4520456dd8ce0892f6

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (160 passed / 0 failed in 110s, exit 0, at 952325d) - evidence: .agentsflower/tasks/.runtime/T-420.evidence/T-420.a2.check_test_studio.txt
Criteria:
- R-01: pass - the admission gate `project_model_allowed(load_project_state(...), tool, raw_model)` (studio.py:3969, 403 return at :3974) precedes every model-backend external path the criterion enumerates: local_adapter.select_best_coding_model (:3987) and local_adapter.chat_completion (:4004) inside the ollama branch, shutil.which (:4033) and _chat_run -> subprocess.Popen (:4044, Popen at :3473) on the CLI branch; no dispatch is reachable before the refusal. The format_chat_prompt prompt-assembly ordering nuance is out of scope per this criterion's own carve-out (deferred to T-248); the attempt-1 repro of it stays linked for T-248 at .agentsflower/tasks/.runtime/T-420.evidence/T-420.repro_tthread_subprocess.txt - evidence: .agentsflower/tasks/.runtime/T-420.evidence/T-420.a2.diff_scope.txt
- R-02: pass - refusal returns 403 with body {"ok": False, "error": "... deactivated for this project", "tool": <tool>, "model": <raw model or tool>} and no `reply` key (studio.py:3969-3979); maybe_persist_research_turn(error=True) writes the assistant turn flagged "error": true (studio.py:3683-3685), so history records an error, not a success. No substitution is possible: execute_chat_query contains no project_model_fallback/enforce_project_model_whitelist call site (those live only in resolve_task_worker_model, :3446), and the enabled path passes raw_model verbatim into _build_chat_argv (:4043) - evidence: .agentsflower/tasks/.runtime/T-420.evidence/T-420.a2.check_test_studio.txt
- R-03: pass - TestChatModelAdmission (test_studio.py:3057) exercises all three paths through the real /api/chat HTTP handler (StudioApiCase -> do_POST :4453 -> execute_chat_query): disabled model -> 403, shutil.which/_chat_run/subprocess.Popen/chat_completion asserted uncalled, persisted assistant turn asserted error-flagged (:3085-3120); disabled platform -> 403 for BOTH a CLI (claude) and ollama, which/_chat_run/chat_completion/select_best_coding_model asserted uncalled (:3122-3154); enabled model -> 200, _chat_run asserted called once, persisted turn asserted without error flag (:3156-3182). All green in the run - evidence: .agentsflower/tasks/.runtime/T-420.evidence/T-420.a2.check_test_studio.txt
- R-04: pass - `git diff --name-only 940c96b..952325d` is exactly the two Allowed files; the test_studio.py change is a single @@ -3054,6 +3054,134 @@ hunk with zero removed lines (pure addition of the class, no edits to existing tests), studio.py is +24/-3 (the gate plus the error flag); `git diff --check` clean; worktree clean at 952325d; full suite `python -m unittest discover -s .agentsflower/tests` -> 880 passed / 0 failed / 6 skipped in 529s, exit 0 - evidence: .agentsflower/tasks/.runtime/T-420.evidence/T-420.a2.diff_scope.txt, .agentsflower/tasks/.runtime/T-420.evidence/T-420.a2.full_suite.txt
New defects (outside the task):
- none - the unrunnable `## Checks` spelling reported by attempt 1 is already corrected in this Task File, and the earlier R-01 ordering observation is now an explicit scope carve-out deferred to T-248 rather than a defect of the 952325d artifact.
Cannot verify, needs:
- nothing - all four criteria were exercised directly at 952325dac1c50bfa37c91f4520456dd8ce0892f6.
Proposed memory updates:
- For the T-248 admission-unification scope (re-confirming attempt 1): chat admission currently sits after format_chat_prompt (studio.py:3966 vs :3969), so T-NNN threads / `Ref: T-NNN` chat inputs still spawn local read-only git subprocesses before refusal; hoisting the gate above prompt assembly makes refusal strictly first.
