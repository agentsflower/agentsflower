# T-460: Refresh the routing catalog to the live Devin model list; complete the non-devin CLI exclusion

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-456
Independent check: tester
Branch: t-460-catalog-live-devin-refresh
Worktree: E:/Projects/AgentFlow/worktrees/t-460-catalog-live-devin-refresh

## Goal

`model-options.json` is stale against the live Devin CLI catalog (`devin models list`, 57 families as of 2026-12-08): it predates the swe-2.1 and swe-2-flash families, effort-id mappings have drifted (`swe-2-1-high` style vs `swe-2-high` style), it carries no free/paid cost signal, and six agy (Antigravity) entries remain routing-eligible even though the human's 2026-12-08 rule makes Devin-only strict - no gemini/claude/codex CLI and no agy at all. Refresh the catalog from the live CLI output so every available devin family stays eligible for Jev scoring with correct concrete effort ids, encode the free/paid distinction so routing prefers free adequate options (free tier per the human on 2026-12-08: swe-2.1 high/max and swe-2-flash high/max; the live list also shows swe-2 high/medium/max free and paid lightning/fast variants), and exclude the remaining non-devin CLI entries with the same `until` mechanism already used for codex/claude. The live `devin models list` is authoritative for what exists (human's 2026-10-21 rule); the human's project-rules amendment of 2026-12-08 is authoritative for policy.

Human mandated this task 2026-12-08 in the Conductor chat. Release bookkeeping (CHANGELOG/VERSION/decisions) stays centralized in T-376.

## Read first

- `.agentsflower/docs/model-options.json` (current options, effort maps, policy text, `until` exclusion mechanism on codex/claude entries)
- `.agentsflower/docs/project-rules.md` (the 2026-12-08 Devin-only amendment)
- `.agentsflower/tools/route.py` (how options/tiers/cost-relevant fields are consumed; what breaks if the shape changes)
- `.agentsflower/tests/test_route.py` (catalog fixture style)
- the T-456 diff on main once merged (the dedup shape this refresh must preserve - T-456 lands first by dependency)

## Allowed files

- `.agentsflower/docs/model-options.json`
- `.agentsflower/tools/route.py`
- `.agentsflower/tests/test_route.py`
- `.agentsflower/tests/test_routing_core.py`
- `.agentsflower/tests/test_routing_scheduler.py`
- `.agentsflower/tests/test_plan_route.py`

## Do not touch

- The admission gate itself, Jev request mechanics, task files of other tasks, ledger state, `questions.md`.
- Live `devin models list` output must not be re-queried inside tests: capture it once into a test fixture during development; unit tests run offline.
- Everything else: other tools, state files, `CHANGELOG.md`, `.agentsflower/VERSION`, `.agentsflower/state/decisions.md`, remotes, pushes.

## Acceptance criteria

- [ ] D-01: every devin-tool family in the live `devin models list` is represented with correct per-effort concrete ids (including swe-2.1 and swe-2-flash families and their lightning variants); no devin catalog entry names a model id absent from the live list. Prove with a fixture-based consistency test that fails on the pre-fix catalog and passes after.
- [ ] D-02: the free/paid distinction is encoded per option/effort in a form route.py can consume, and the routing inputs presented to Jev carry it, so cost-aware choice is possible; the policy text instructs preferring free adequate options per the human's 2026-12-08 rule while keeping every available devin model eligible.
- [ ] D-03: all non-devin CLI entries (every agy option, with codex/claude already excluded) carry a working exclusion (`until` or the established mechanism) referencing the human's 2026-12-08 instruction; routing can never select them, and backup-candidate generation cannot either.
- [ ] D-04: no dangling or stale references: `prefer`, `floor`, `recommended` tiers and the policy text are internally consistent and consistent with the human's rules (incl. the floor question in the swe-2.1 era - the chosen floor/prefer values must be justified in the Result against the human's instruction, not silently inherited).
- [ ] D-05: the T-456 dedup shape (no two same-tier options resolving to the same concrete model) is preserved and its invariant test still passes; full routing test files green; no new full-suite failures beyond documented ambient flakes.

## Checks

- `python -m unittest discover -s .agentsflower/tests` - D-01, D-03, D-05
- `git diff --check` - hygiene

## Result
