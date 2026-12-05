# T-446: Integrated check must apply Setup links in trial-merge trees

Role: developer
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 0
Effort: high

## Goal

Bug found in installed project (NotebookLM extension, 2026-11-29): `detached_trees()` in tools/gate.py checks out trial-merge trees but never applies `## Setup: - link:` junctions. For Node projects `frontend/node_modules` is absent in the trial tree, so `npm test` fails with 'vitest is not recognized' and NO JS task can ever pass accept.py's integrated check. Template defect, unrelated to product code.

## Required behavior

In `integrated_problems` (or detached_trees), after checkout and before run_checks: for each `Setup: - link:` entry create the junction (mirror run_task.py make_link logic, cmd mklink /J on Windows, symlink elsewhere); remove the junction in a finally BEFORE the worktree is removed — git worktree remove follows junctions and would delete the main folder target contents (the exact 2.11.4 hazard). Local patch reference implementation exists in the NotebookLM project install (code_3/.agentsflower/tools/gate.py, integrated_problems). Add regression coverage: a task with a link setup passes integrated check with the linked resource visible; main-folder target intact after cleanup. CHANGELOG entry + version bump + decisions entry per template rules; migration notes for installed projects.

## Evidence

Reproduction: any Node workspace project task with `## Checks: npm --prefix frontend test -- --run` and `## Setup: - link: frontend/node_modules` — accept.py stops at 'the integrated result does not pass the task Checks' with vitest-not-recognized in the accept log.
