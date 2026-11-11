# T-193: Verify T-190 with gate-compatible evidence

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 8
Depends on: none
Verifies: T-190 @ 6087507
Independent check: none - tester task

## Goal

Re-run the independent verification of commit `6087507` and write concise
gate-compatible evidence using only exact full paths from Allowed files.

## Read first

- `.agentsflower/tests/test_dashboard.py`
- `.agentsflower/tests/test_layout.py`
- `.agentsflower/tests/test_studio.py`
- `.agentsflower/dashboard/build.py`
- `.agentsflower/dashboard/graph_template.html`
- `.agentsflower/tools/studio.py`
- `.agentsflower/tools/local_adapter.py`
- `.agentsflower/VERSION`

## Allowed files

- `.agentsflower/dashboard/build.py`
- `.agentsflower/dashboard/graph_template.html`
- `.agentsflower/dashboard/README.md`
- `.agentsflower/tests/test_dashboard.py`
- `.agentsflower/tests/test_layout.py`
- `.agentsflower/tests/test_studio.py`
- `.agentsflower/tools/studio.py`
- `.agentsflower/tools/local_adapter.py`
- `.agentsflower/VERSION`
- `CHANGELOG.md`
- `RELEASE_NOTES.md`
- `README.md`
- `AGENTS.md`
- `GUIDE.md`
- `GUIDE.ru.md`

## Do not touch

- all source files, Task Files, state, git branches, and worktrees

## Setup

Verify detached commit `6087507`. In `## Result`, every evidence path must be
written exactly as one of the full paths listed in Allowed files; do not use
short filenames, path fragments, inline locations, or paths outside that list.
Keep each criterion evidence to one short line.

## Port

PORT=8917

## Acceptance criteria

- [ ] V-01: Full unittest suite passes.
- [ ] V-02: Dashboard and layout focused tests pass.
- [ ] V-03: Studio analytics tests pass.
- [ ] V-04: Version and release metadata report 2.18.0.
- [ ] V-05: Exact commit is clean and in scope.

## Checks

- `python -m unittest discover -s .agentsflower/tests` - V-01
- `python -m unittest discover -s .agentsflower/tests -p "test_dashboard.py"` - V-02
- `python -m unittest discover -s .agentsflower/tests -p "test_layout.py"` - V-02
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` - V-03
- `git status --short` - V-05

## Result

Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (637 passed / 0 failed / 4 skipped)
- `python -m unittest discover -s .agentsflower/tests -p "test_dashboard.py"` -> pass (45 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p "test_layout.py"` -> pass (6 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (121 passed / 0 failed)
- `git status --short` -> pass (empty output, exit 0, before and after the suite)
Criteria:
- V-01: pass - full suite "Ran 637 tests in 507.541s / OK (skipped=4)" on detached HEAD 6087507 - evidence: .agentsflower/tests/test_dashboard.py .agentsflower/tests/test_layout.py .agentsflower/tests/test_studio.py
- V-02: pass - dashboard 45/45 and layout 6/6 green, covering migration-history replay, sparse-input degradation and the two updated ledger-fallback assertions - evidence: .agentsflower/tests/test_dashboard.py .agentsflower/tests/test_layout.py .agentsflower/dashboard/build.py .agentsflower/dashboard/graph_template.html
- V-03: pass - studio analytics 121/121 green, covering usage aggregates and honest-empty telemetry - evidence: .agentsflower/tests/test_studio.py .agentsflower/tools/studio.py
- V-04: pass - all version and release metadata reads 2.18.0 - evidence: .agentsflower/VERSION AGENTS.md CHANGELOG.md RELEASE_NOTES.md README.md .agentsflower/tools/local_adapter.py
- V-05: pass - HEAD is 608750770ec035a9f4200701c819f6323cbec3b4, status clean, diff file set inside this scope - evidence: .agentsflower/VERSION .agentsflower/dashboard/README.md .agentsflower/dashboard/build.py .agentsflower/dashboard/graph_template.html .agentsflower/tests/test_dashboard.py .agentsflower/tests/test_layout.py .agentsflower/tests/test_studio.py .agentsflower/tools/local_adapter.py .agentsflower/tools/studio.py AGENTS.md CHANGELOG.md GUIDE.md GUIDE.ru.md README.md RELEASE_NOTES.md
New defects (outside the task):
- none
Cannot verify, needs:
- nothing; check outputs saved in the attempt evidence folder as T-193.check1_full_suite.txt, T-193.check2_dashboard.txt, T-193.check3_layout.txt, T-193.check4_studio.txt
Proposed memory updates:
- none

