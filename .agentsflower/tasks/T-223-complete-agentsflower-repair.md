# T-223: Complete AgentsFlower repair release

Role: developer
Tool: devin
Model: swe-2-max, effort=max
Routing exception: Human explicitly permits temporary Stage 9 repair launches on Devin swe-2-max when Jev effort selection is uncertain (2026-11-11).
Stage: 9
Depends on: T-212
Independent check: tester
Branch: t-223-complete-agentsflower-repair
Worktree: E:/Projects/AgentFlow/worktrees/t-223-complete-agentsflower-repair
Resume: none

## Goal

Finish the remaining approved repairs as one coherent patch release, building
on independently accepted T-212. The human requested a quick, simple repair
without waiting for the broken background Orchestrator. This task consolidates
T-210, T-211 and T-213 through T-221. Read their contracts for the exact original
acceptance details. Those planning contracts are currently untracked in main;
read them from `E:/Projects/AgentFlow/code/.agentsflower/tasks/` if they are
absent in this worktree. The human exception is recorded in the main project's
rules. Fix product code only inside this worktree, produce one
clean commit, and fill this Task File's Result at its original main path.

## Read first

- `.agentsflower/docs/project-rules.md`
- `.agentsflower/tasks/T-210-fix-install-and-legacy-migration.md`
- `.agentsflower/tasks/T-211-restore-ci-and-distribution-checks.md`
- `.agentsflower/tasks/T-213-worker-entry-paths.md`
- `.agentsflower/tasks/T-214-jev-response-validation.md`
- `.agentsflower/tasks/T-215-model-selection-admission.md`
- `.agentsflower/tasks/T-216-cli-probes-and-fallback.md`
- `.agentsflower/tasks/T-217-windows-background-launch.md`
- `.agentsflower/tasks/T-218-mcp-provider-status.md`
- `.agentsflower/tasks/T-219-sha-bound-acceptance.md`
- `.agentsflower/tasks/T-220-historical-stage-revalidation.md`
- `.agentsflower/tasks/T-221-multi-project-reliability.md`

## Allowed files

- `.agentsflower/tools/`
- `.agentsflower/tests/`
- `.agentsflower/docs/`
- `.agentsflower/roles/`
- `.agentsflower/commands/`
- `.agentsflower/tasks/_template.md`
- `.agentsflower/dashboard/`
- `.agentsflower/studio/`
- `.agentsflower/README.md`
- `.agentsflower/VERSION`
- `.agentsflower/state/decisions.md`
- `.github/workflows/ci.yml`
- `AGENTS.md`
- `CLAUDE.md`
- `CHANGELOG.md`
- `README.md`
- `GUIDE.md`
- `GUIDE.ru.md`
- `RELEASE_NOTES.md`
- `pyproject.toml`
- `setup.py`
- `MANIFEST.in`
- `src/agentsflower/`

## Do not touch

- `.agentsflower/state/tasks.md`
- `.agentsflower/state/handoff.md`
- `.agentsflower/state/current-step.md`
- Existing Task Files other than this task's Result; preserve all original records.
- Existing product installations, machine-wide settings and scheduled tasks.
- Git remotes, pushes, tags, publication, deployment and provider/account configuration.

## Acceptance criteria

- [ ] R-01: Installer preserves T-212 guards and migrates a legacy-only fixture to .agentsflower without losing state, tasks or project-owned files. Updated pointers and ignored runtime match the new layout; repeat update is a no-op. Verify injected interrupted migration recovery. A fresh install builds an empty dashboard. Initial Git commit excludes unrelated files.
- [ ] R-02: CI commands and the package/MCP integration scripts use actual AgentsFlower paths and distribution/resource names. Wheel and sdist install and run outside the checkout in disposable environments. Keep the existing OS/Python matrix. Record which commands ran locally; do not invent a remote Actions result.
- [ ] R-03: Generated and manual worker instructions point to readable role/protocol/task files in canonical, legacy and workspace fixtures. Fix recovery hints, launcher name and CLI documentation. Tests read the named files instead of asserting a stale literal.
- [ ] R-04: Invalid Jev answers, missing fields/request IDs and nonfinite/out-of-range numbers produce persisted failed assessments and never apply or admit a model. Valid answers retain independent score, effort and option confidence.
- [ ] R-05: A policy-preferred candidate with probability 1% is never labelled a high-confidence automatic choice. Medium-band confirmation is explicit and bound to the assessment/contract. Admission rechecks role, date windows, configured project restrictions and resolved identity. Planning respects the project floor. Explain when complexity is binding versus advisory.
- [ ] R-06: Model-access probes use the worker's concrete model/effort and safe profile settings, require an actual successful response and reject error payloads even at exit zero. Distinguish account/model denial, provider hold and capacity wait. Test selection and probing of an adequate unheld backup, and refusal when none exists.
- [ ] R-07: Windows background prompts and scheduled actions resolve actual files. Disabled tasks display disabled. Dry-run changes no files and consumes no notification. Test behavior in disposable fixtures. Do not alter the real machine's scheduled tasks.
- [ ] R-08: Managed MCP configuration migrates to an existing server while foreign entries survive. Malformed/unmanaged conflicts fail before writes. Provider 401 never shows authenticated; cached data is marked stale. UI and docs accurately expose catalogue-only versus executable providers and actual MCP tool names.
- [ ] R-09: A stale Tester SHA requests new review instead of repeated acceptance. Gate audits Task File history under both layouts and allows the legitimate _template.md product change. Exact-SHA review remains mandatory and verify/done precede cleanup.
- [ ] R-10: Restore explicit, reproducible current-layout equivalents for historical stage checks without falsifying previous results. Missing or failing equivalents fail revalidation. Preserve archived contracts. Identify Stage 8 reconciliation needs for the Conductor without editing its ledger or plan.
- [ ] R-11: Canonical and legacy fixtures are discovered by shared scheduling and reports; project parallel limits apply. Template-check failure is distinct from drift. Studio deduplicates parent/code projects and retains Git context. Use only the approved AgentsFlower source authority.
- [ ] R-12: Include meaningful regression tests for the reported failures and pass the full suite. Ensure a real simulated CLI lifecycle covers instructions, changed SHA, independent Tester and acceptance. Clearly identify checks that still require a real provider, logon or remote Actions.
- [ ] R-13: Bump the patch version consistently, update entry blocks, changelog, dated decision and practical migration instructions. The commit is clean, scoped, and usable by existing callers.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `python .agentsflower/tests/check_package.py`
- `python .agentsflower/tests/check_mcp.py`
- `git diff --check`

## Result
