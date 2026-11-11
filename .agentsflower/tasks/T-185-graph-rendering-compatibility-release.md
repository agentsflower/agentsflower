# T-185: Cross-project graph rendering compatibility and 2.8.0 release

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Backup Tool: devin
Backup Model: gpt-6-astra-high, effort=high
Stage: 8
Depends on: none
Branch: t-185-graph-rendering-compatibility-release
Worktree: E:\Projects\AgentFlow\worktrees\AgentFlow-t-185-graph-rendering-compatibility-release
Independent check: tester
Resume: none

## Goal

Diagnose and fix the graph display failure affecting the Gemini to Word,
AntiBrowser, and Transcript Youtube project shapes. Make the graph renderer
backward-compatible with the real data variants, add focused regression
coverage, and prepare the template release metadata for version 2.8.0.

## Read first

- AGENTS.md
- .agentsflower/docs/ai-handoff-protocol.md
- .agentsflower/docs/project-rules.md
- .agentsflower/docs/project-plan.md
- .agentsflower/state/known-issues.md
- .agentsflower/dashboard/
- .agentsflower/tools/
- CHANGELOG.md
- .agentsflower/VERSION

## Allowed files

- Graph/dashboard source files and their focused tests
- Release metadata required for 2.8.0: `.agentsflower/VERSION`, `CHANGELOG.md`, `RELEASE_NOTES.md`, README version markers, and scoped migration documentation
- No canonical memory files under `.agentsflower/state/` and no Task Files

## Do not touch

- `.agentsflower/state/`
- `.agentsflower/tasks/`
- `.agentsflower/docs/project-plan.md`
- Production deployment, tags, pushes, or external repositories

## Setup

nothing

## Port

PORT=8910

## Rebuild together

nothing

## Acceptance criteria

- [ ] C-01: Root cause of the blank/broken graph view is identified and fixed for Gemini to Word, AntiBrowser, and Transcript Youtube data shapes.
- [ ] C-02: Regression coverage proves all three project shapes render a usable graph or explicit empty state without uncaught errors.
- [ ] C-03: Optional, legacy, sparse, and malformed graph inputs degrade deterministically without breaking unrelated dashboard pages.
- [ ] C-04: Release metadata consistently reports version 2.8.0 and documents migration/compatibility behavior.
- [ ] C-05: Focused checks and the full required unittest suite pass.

## Checks

- `python -m unittest discover -s .agentsflower/tests` - C-05
- `<worker-selected focused graph regression command>` - C-01, C-02, C-03
- `<worker-selected version consistency command>` - C-04

## Result
Outcome: blocked
Files: none changed - worktree clean, no commit made
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> not run (no artifact; stopped at contract scope before implementation)
Criteria:
- C-01: partial - root cause identified with reproduction on the real projects (see "Found, not fixed"); the fix itself was not applied because the contract authorizes no file that would contain it
- C-02: unverified - blocked before implementation
- C-03: unverified - blocked before implementation
- C-04: unverified - blocked before implementation; the 2.8.0 target itself needs explicit human confirmation (see Question)
- C-05: unverified - no artifact to run the suite against
Question or reason:
This Task File's `Allowed files` authorizes none of the files the task requires. `gate.py paths()` parses the section to only `['graph/dashboard']`: bullet 1 contributes just the literal first token `graph/dashboard` (which `overlap()` never matches against `.agentsflower/dashboard/...`), and bullet 2 stops parsing at its first comma-part (`Release metadata required for 2.8.0: ...`) because it begins with prose, so the backticked `.agentsflower/VERSION`, `CHANGELOG.md`, `RELEASE_NOTES.md` and the README/migration paths are never reached. Any commit touching the graph sources, the focused test, `.agentsflower/VERSION`, `CHANGELOG.md`, `RELEASE_NOTES.md`, `README.md`, `AGENTS.md` or a migration doc would fail verify as "changed file outside Allowed files". This is the carrier-defect class already in known-issues (T-082->T-084, T-094->T-095, T-144->T-148): the contract must be re-issued with the full file set declared explicitly - one path per bullet, each bullet starting with a backticked or bare path. Suggested set: `.agentsflower/dashboard/build.py`, `.agentsflower/dashboard/graph_template.html`, `.agentsflower/tests/test_dashboard.py` (or a new focused test file), `.agentsflower/VERSION`, `CHANGELOG.md`, `RELEASE_NOTES.md`, `README.md`, `AGENTS.md` (template-owned version line kept in step by install.py), `.agentsflower/dashboard/README.md` (data-contract note if the new behavior is documented), `.agentsflower/tools/studio.py` and `.agentsflower/tools/local_adapter.py` (hardcoded `2.17.0` fallback / User-Agent - include if C-04 means consistent version reporting everywhere, otherwise leave pinned and say so), plus the scoped migration doc path the successor chooses.
Second question: `2.8.0` is a version regression against current `VERSION` 2.17.0 and the 2.17.0 CHANGELOG head. The approved Stage 8 plan text repeats `2.8.0` twice, so I treated it as intentional; but a lower VERSION makes `install.py --update` and `upstream.py` treat installed 2.17.0 projects as newer than the template, and `2.8.0` was already used on 2026-10-08 (decisions.md). An explicit confirmation that 2.8.0 rather than 2.18.0 is intended would remove that ambiguity.
Found, not fixed:
- ROOT CAUSE (C-01): `.agentsflower/dashboard/build.py` replays git history only for `.agentsflower/state/tasks.md` and the pre-2.1 `state/tasks.md` - `history()` log pathspec and its `git show` fallback at lines ~128-136 - and `git_dates()` at lines ~78-92 indexes only `.agentsflower/tasks` plus root `tasks/`. A project migrated `.agentflow` -> `.agentsflower` therefore loses its whole pre-migration ledger and task-file history: every task `timeline` collapses onto the single migration commit, `createdAt`/`endAt` all equal that commit, and `created`/`updated` degrade to the ledger `Updated` column. Verified on the real data: Gemini to Word has 55 ledger commits under `.agentflow/state/tasks.md` vs 1 under `.agentsflower/state/tasks.md` (migration 2026-10-26), Transcript Youtube 5 vs 1 (migration 2026-10-28), AntiBrowser 24 vs 18 (migration ~2026-10-24); this template repo itself loses 60 of 103 ledger commits. Effect: all task bars stack at one x-position while the axis spans the full repo history (GTW ~351 days from 2025-11, TY ~554 days from 2025-04), so the Gantt draws but looks blank/broken. Headless-Chrome `--dump-dom` of each rebuilt `out/graph.html` shows svg/rect output present but every bar an overlapping ~5px sliver at x~=0 - usable-graph failure, not a build or JS exception.
- Fix plan (not applied): add `.agentflow/state/tasks.md` to the `history()` log pathspec and to the `git show` fallback chain (prefer `LEDGER_REL`, then `.agentflow/...`, then `state/...`); add `.agentflow/tasks` to `git_dates()` and normalize `tasks/`, `.agentflow/tasks/`, `.agentsflower/tasks/` paths onto `<TASKS_REL>/<basename>`; extend `DOC_RE` (line ~250) with `.agentsflower/` so worker commits touching the flow dir stay doc-classified; in `graph_template.html` make `NOW`, `TC`, `T0`, `recompute()`, `statusAt()` and the pings/commits maps tolerate empty arrays and non-finite dates so sparse/malformed payloads degrade to a defined empty state instead of a NaN blank page (C-03).
- Regression coverage plan (C-02): a temp-git-repo fixture in `test_dashboard.py` replaying the `.agentflow` -> `.agentsflower` migration (project rules permit disposable repos in OS temp), asserting task timelines keep pre-migration points, `createdAt` uses the `.agentflow/tasks` first commit, and dep edges carry their real t0; plus payload assertions that empty/sparse/malformed inputs build without crash and template-source assertions that the JS guards exist. All three named projects currently rebuild cleanly (44/104/10 tasks) - the failure is rendering-level, already reproduced manually.
- Note for the successor's tester: `out/` is git-ignored, so checking the rendered page needs a rebuilt fixture payload or the real projects' regenerated `out/graph.html` in headless Chrome (`chrome --headless=new --dump-dom` works on this machine).
- Unrelated consistency finding kept out of scope: the `AGENTS.md` version line and the hardcoded `2.17.0` strings in `studio.py`/`local_adapter.py` would keep reporting 2.17.0 after a 2.8.0 metadata change unless they are included or consciously documented as pinned.
Proposed memory updates:
- known-issues.md: carrier-defect instance #4 - a developer Task File whose `Allowed files` mixes prose with backticked comma lists parses to `['graph/dashboard']` only, because a prose-first comma-part stops the parser and a literal `Graph/dashboard` token never overlaps `.agentsflower/dashboard/`. Orchestrator checklist: every `Allowed files` bullet must begin with a backticked or bare repo path; a preflight warning when a developer task's parsed allowed set contains no existing repo path would catch this class.
- known-issues.md (dashboard class): projects migrated `.agentflow` -> `.agentsflower` lose their pre-migration ledger/task-file history in `build.py` `history()`/`git_dates()`, collapsing every task timeline onto the migration commit; the T-185 successor carries the fix.
