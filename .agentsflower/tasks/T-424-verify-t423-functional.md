# T-424: Verify catalogue CLI defaults (functional tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-423
Independent check: none
Branch: t-424-verify-t423-functional
Worktree: E:/Projects/AgentFlow/worktrees/t-424-verify-t423-functional
Resume: none
Verifies: T-423 @ 402b44bc6883ba3747c27a1079ddffcddc8c96cf

## Goal

Independently verify T-423 artifact 402b44bc6883ba3747c27a1079ddffcddc8c96cf: every managed CLI's empty-Model path resolves a catalogue-declared true default; a flag-deactivated resolved default is refused at launch and chat; an undeclared default refuses (automated) or warns (manual) rather than silently executing; ollama remains honestly uncovered by static declaration. Drive the documented repro and real endpoint/launch cases in a checkout of 402b44bc6883ba3747c27a1079ddffcddc8c96cf with your own driver.

## Read first

- `.agentsflower/tasks/T-423-catalogue-cli-defaults.md` (contract under test, Result at 402b44bc6883ba3747c27a1079ddffcddc8c96cf)
- `.agentsflower/tools/route.py` (cli_default_model, admission)
- `.agentsflower/tools/quota_groups.py` (option_for)
- `.agentsflower/tools/studio.py` (execute_chat_query)
- `.agentsflower/docs/model-options.json` (tool-named options)

## Allowed files

- `.agentsflower/tasks/.runtime/T-424.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_route.py"` (in a checkout of 402b44bc6883ba3747c27a1079ddffcddc8c96cf)

## Acceptance criteria

- V-01: [functional] cli_default_model returns the declared real default for devin, codex, claude and agy from the live catalogue - independently confirm each value is the CLI's true default per the catalogue/policy evidence
- V-02: [functional] reproduce the R-02 repro: deactivate the declared devin default, launch Tool: devin with an empty Model line - refused (managed and manual paths); the same deactivation refuses chat 403 before any backend runs
- V-03: [functional] an empty-Model path on a managed CLI with no declared default refuses visibly (automated) or warns visibly (manual); flag-clean defaults execute normally
- V-04: [functional] suite passes at 402b44bc6883ba3747c27a1079ddffcddc8c96cf; record pass/fail counts

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_route.py"` -> pass (30 passed / 0 failed, ran at HEAD 402b44bc6883ba3747c27a1079ddffcddc8c96cf)
Criteria:
- V-01: pass - my own driver on the live catalogue: cli_default_model("devin")=="swe-2-high", ("codex")=="gpt-6.1-sol", ("claude")=="sonnet", ("agy")=="gemini-3.8-flash-medium"; each tool-named option's flat "model" declares the value and its "what" asserts it is the CLI's own default; the agy value equals its default_effort medium model_by_effort; option_for("devin","swe-2-high") still resolves the family option "devin-swe-2" so named-model resolution is unchanged; cli_default_model("ollama")=="" and no "ollama" tool-named option exists - a local runtime's default is honestly not statically declared - evidence: .agentsflower/tasks/.runtime/T-424.evidence/T-424.t424_driver.py, .agentsflower/tasks/.runtime/T-424.evidence/T-424.t424_driver_output.txt
- V-02: pass - the documented R-02 repro executed independently: Tool devin + empty Model line + project flags deactivating swe-2-high -> route.admission refused on the managed launch (tool="devin") and on the --manual path (tool=None), both with "model 'swe-2-high' on 'devin' is deactivated for this project"; real HTTP POST /api/chat against StudioHandler returned 403 with the same reason and _chat_run was never invoked (refusal before any backend); flag-clean flags admitted both launch paths and the empty-model chat executed (200) - evidence: .agentsflower/tasks/.runtime/T-424.evidence/T-424.t424_driver.py, .agentsflower/tasks/.runtime/T-424.evidence/T-424.t424_driver_output.txt
- V-03: pass - undeclared default (tool-named option carrying no "model"): managed launch refused visibly with "the catalogue declares no default model for 'devin': an empty Model line cannot bind the model the session runs - name the model in the Task File"; --manual attempt not refused but visibly warned on stderr and evidence["warning"] recorded; empty-model chat refused 403 "no default model declared" before the backend spawned; flag-clean declared defaults execute (devin launch admitted, chat 200). Supplementary probe: codex/claude empty-Model managed launches resolve their declared defaults then refuse visibly on their declared 'until 2026-10-17' window - the whole codex/claude families carry that window, so this is the catalogue's declared-validity verdict, not silent execution - evidence: .agentsflower/tasks/.runtime/T-424.evidence/T-424.t424_driver_output.txt, .agentsflower/tasks/.runtime/T-424.evidence/T-424.t424_probe_window.txt
- V-04: pass - the listed check ran 30 tests, 0 failures, at 402b44bc6883ba3747c27a1079ddffcddc8c96cf; supplementary full-suite run at the same commit: 897 tests, OK (6 skipped) - evidence: .agentsflower/tasks/.runtime/T-424.evidence/T-424.check_test_route.txt, .agentsflower/tasks/.runtime/T-424.evidence/T-424.check_full_suite.txt
New defects (outside the task):
- none. Observation, not a defect: codex/claude empty-Model managed launches currently refuse on the family-wide declared 'until 2026-10-17' catalogue window; the refusal is explicit and self-explaining, consistent with every other codex/claude option today - refresh the catalogue window when the project re-vouches for those CLIs.
Cannot verify, needs:
- none
Proposed memory updates:
- known-issues.md could note: the codex/claude tool-named default entries share the family 'until 2026-10-17' validity window, so their empty-Model launches visibly refuse until the catalogue is refreshed - expected, not a regression.
