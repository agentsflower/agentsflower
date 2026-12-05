# T-T-404: Review executable checks API (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-235 @ 4335e0b4170320c497594355454c1dbf3b390fe8
Independent check: none - independent reviewer

## Goal

Review-only verification of T-235's artifact at the exact
SHA `4335e0b4170320c497594355454c1dbf3b390fe8` in a fresh
detached checkout and session. Do not modify anything.

Read `git show 4335e0b4170320c497594355454c1dbf3b390fe8`
and judge:

- Emission: backticked bullets for payload checks and the
  default; quoting/escaping of commands with quotes or
  backslashes is safe through gate.commands() parsing.
- Refusal: evaluate()'s zero-executable problem fires for a
  developer task (not testers or other roles), is
  diagnosable, and cannot be bypassed by an empty Checks
  section or whitespace-only bullets.
- Integration: studio.register_task_pool writes both the
  single-string and list payload shapes correctly; the
  verify/done shared path uses the same evaluate().
- Tests: the new coverage exercises real registration and
  real gate evaluation on disposable repos, not mocks of
  the internals.
- Scope: the four allowed files only.
- Honesty: every Result claim matches the code, incl. the
  /api/task/create parity gap and the _template.md
  consequence disclosures.
## Acceptance criteria

- [ ] R-01: Check emission and quoting are parse-safe for
  all payload shapes.
- [ ] R-02: Zero-executable refusal is role-scoped,
  diagnosable, unbypassable.
- [ ] R-03: register/verify/done integration consistent.
- [ ] R-04: Tests drive real registration and evaluation.
- [ ] R-05: Diff scope is the four allowed files; no Result
  claim contradicts the code.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (no output, clean tree at 4335e0b4170320c497594355454c1dbf3b390fe8)
Supplementary evidence run (not in ## Checks):
- `python -B -m unittest discover -s .agentsflower/tests -p "test_gate.py"` -> pass (4 ran / 0 failed)
- `python -B -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (142 ran / 0 failed)
- `python -B -m unittest discover -s .agentsflower/tests` -> pass (846 ran / 0 failed / 6 skipped, matches the claimed counts)
Criteria:
- R-01: pass - .agentsflower/tools/studio.py:1172-1180 emits `- \`cmd\`` bullets for a payload `checks` list, a single string (wrapped to a list), and the default when absent/empty/whitespace-only/non-list; probed gate.commands() (`tools/gate.py:104-105`, `` `([^`]+)` ``) round-trips quotes and backslashes verbatim: `python -c "print(1)"` -> `python -c "print(1)"`, `pytest tests\unit -k "a b"` -> unchanged
- R-02: pass - .agentsflower/tools/gate.py:878-881 places the zero-commands problem inside `if t["role"] == "developer"` only; message names cause and fix ("a check bullet must wrap the command in backticks"); probed: empty section, `- none`, `-   `, `- `` `, and whitespace-only bullet sections all parse to [] -> refusal; test_zero_executable_commands_fails_verify and test_empty_checks_section_fails_verify pass showing nonzero exit naming "no executable commands"
- R-03: pass - payload `checks` reaches register_task_pool via all pool endpoints (.agentsflower/tools/studio.py:4401-4411 pool/register, task/register, task/batch, plus synthesis register/approve at 1058-1059); verify() (gate.py:937) and done() (gate.py:971) both call the same evaluate() so the new problem refuses on both paths; test_register_parse_verify_walk passes end to end
- R-04: pass - .agentsflower/tests/test_studio.py new tests drive real HTTP calls through a live StudioHandler (StudioApiCase, HTTPServer on ephemeral port) into real register_task_pool on temp projects; .agentsflower/tests/test_gate.py runs real `gate.py` subprocesses on disposable git repos (git init/worktree/commit) with no mocks of gate or studio internals
- R-05: pass - `git show --name-only` lists exactly .agentsflower/tools/studio.py, .agentsflower/tools/gate.py, .agentsflower/tests/test_studio.py, .agentsflower/tests/test_gate.py (the four allowed files); every Result claim re-verified against code, incl. the /api/task/create parity gap (studio.py:4512 still emits the non-backticked default bullet; endpoint synthesis-gated at 4428) and the _template.md:66 consequence disclosure (all-manual Checks on a developer task now refuse verify even with a done tester)
New defects (outside the task):
- gate.commands() truncates at the first inner backtick: a payload check containing a literal backtick is emitted into the Task File but parses to a different (prefix) command than declared; likewise a newline inside a payload check splits the bullet and drops the tail from ## Checks. Pre-existing parser behavior, low severity, generator never produces such input itself; sanitizing payload checks would be a follow-up.
- A backtick-wrapped whitespace check (`- \` \``) parses as command ' ' which exits 0 under pwsh/powershell -Command, so a hand-written Task File could carry a vacuous check that still counts as executable. Equivalent no-ops (`exit 0`, `true`, `echo ok`) are already available to any Task File author, the generator strips whitespace payload checks to the default, and the named bypass vectors (empty section, whitespace-only bullets) are blocked - noted for completeness, not a regression.
Cannot verify, needs:
- nothing - review performed in detached clean checkout of 4335e0b4; worktree left clean (git status --porcelain empty after all runs)
Proposed memory updates:
- none
