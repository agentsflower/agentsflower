# T-254: Jev top-level JSON type safety (F10a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-254-jev-json-type-safety
Worktree: E:/Projects/AgentFlow/worktrees/t-254-jev-json-type-safety
Resume: none

## Goal

`route.py`'s `ask()` parses the Jev API response body and indexes
`d["answers"]` directly. A well-formed HTTP 200 carrying a top-level JSON
type other than an object - a list `[]`, `null`, a bare string/number - or
an object missing `answers` raises TypeError/KeyError that escapes as an
unhandled crash rather than a persisted `failed` assessment with a
diagnosable refusal. Make response-shape handling explicit: validate the
parsed body is a dict with a usable `answers` before indexing; any other
shape becomes a `NoDecision`/persisted failed assessment with a clear,
diagnosable reason - never a traceback, never silently usable evidence.
Keep the existing retry/backoff and timeout behavior unchanged.

## Read first

- `.agentsflower/tools/route.py` (`ask()` near line 312, `NoDecision`,
  `validate_answers`, where assessment status is persisted)
- `.agentsflower/tests/test_route.py` for opener-injection fixtures

## Allowed files

- `.agentsflower/tools/route.py`
- `.agentsflower/tests/test_route.py`

## Do not touch

- `supported_efforts`, option selection math, other tools, state files,
  remotes, pushes, deployment.
- Do not weaken `validate_answers`'s structural checks.

## Acceptance criteria

- [ ] J-01: HTTP 200 with top-level `[]`, `null`, string, or number body ->
  persisted failed assessment (or NoDecision) with a diagnosable reason;
  no uncaught TypeError/KeyError.
- [ ] J-02: HTTP 200 object missing `answers` -> same safe failure path.
- [ ] J-03: A normal well-formed response still routes and persists as
  before (regression guard).
- [ ] J-04: Regression coverage executes nonzero cases using the injected
  opener for each malformed body shape and the healthy one.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_route.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: 8c11648 on t-254-jev-json-type-safety
Files:
- .agentsflower/tools/route.py - ask() validates the parsed HTTP 200 body is a dict carrying a dict 'answers' before indexing; any other shape raises NoDecision, which route() persists as a failed assessment
- .agentsflower/tests/test_route.py - Fake.raw literal-body mode plus two tests: malformed top-level shapes -> persisted failed record through the stand-in server, and ask() driven through the injected opener for every malformed shape and the healthy one
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_route.py"` -> pass (16 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> fail (701 passed / 1 failed, 6 skipped) - pre-existing environment defect, see Question or reason
- `git diff --check` -> pass
Criteria:
- J-01: pass - test_http200_malformed_top_level_is_a_persisted_failure: bodies "[]", "null", '"text"', "7" -> rc 3, T-001.route.json status 'failed' with an 'HTTP 200' reason, no traceback
- J-02: pass - body '{"model": "jev-1.13.0"}' (object without answers) -> same persisted failed path, reason "without an 'answers' object"
- J-03: pass - the 14 pre-existing test_route.py tests stay green; the healthy shape in the opener test still returns answers+meta
- J-04: pass - test_ask_rejects_non_object_bodies_via_the_injected_opener drives route.ask with opener= for "[]", "null", '"text"', "7", "{}", '{"answers": []}' plus a healthy body
Question or reason:
- The whole-suite Check fails deterministically on this host BEFORE my change (verified: stashed both files, test_install.test_git_init_dry_run_creates_nothing still fails on base 787f042). It expects a 'git commit' action in the dry-run plan, but install.py's `git -C <target> rev-parse --verify HEAD` probe (install.py:512) succeeds because %TEMP% sits inside the C:/Users/Win10Pro git repository, so no commit action is recorded. Repair needs install.py or test_install.py (e.g. GIT_CEILING_DIRECTORIES isolation of the probe or the fixture) - both outside Allowed files. Orchestrator decision: this is the documented environmental defect (identical on the unmodified base, same failure seen by every Stage 10 task on this host) - outcome recorded completed with the check disclosed; the installer/fixture isolation gap is registered as a candidate follow-up leaf. Task work is committed and its criteria are fully verified.
Found, not fixed:
- .agentsflower/tools/install.py + .agentsflower/tests/test_install.py - the git-init HEAD probe is not isolated from parent repositories above the target dir, so dry-run install and its test break whenever the target sits inside an enclosing git worktree (here: user profile is a repo)
Proposed memory updates:
- known-issues: C:/Users/Win10Pro is a git worktree, so %TEMP% fixtures leak its HEAD into git rev-parse probes - test_git_init_dry_run_creates_nothing fails deterministically on this host; candidate fix is GIT_CEILING_DIRECTORIES isolation in the installer probe or the test env
