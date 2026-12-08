# T-465: Review live-devin catalog refresh (review tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-460
Independent check: none
Branch: t-465-review-t460
Worktree: E:/Projects/AgentFlow/worktrees/t-465-review-t460
Resume: none
Verifies: T-460 @ ed65a7230a2c175836552401f4ee620554d3d4f6

## Goal

Independently review T-460 artifact ed65a7230a2c175836552401f4ee620554d3d4f6 by
checklist in a disposable checkout: (1) `git show
ed65a7230a2c175836552401f4ee620554d3d4f6` - every changed file sits inside the
task's Allowed files (model-options.json, route.py if touched, the four routing
test files); (2) catalog integrity: every devin option's concrete ids appear in
the captured live list fixture, `model_by_effort` maps are tier-correct, bare
no-effort ids stay unmapped, the stale `kimi-k3-medium` id is gone, no option
names a model id absent from the live list; (3) exclusion correctness: every
non-devin option carries `until` + `what` referencing the 2026-12-08 rule and
fails static_reason - backup/failover generation cannot select them either;
(4) policy coherence: `floor` (`devin-swe-2.1`/high), `prefer` (["devin"]),
`recommended` (free-first ordering) and the policy text are internally
consistent and consistent with the human's amendment; the Result's floor
justification is honest, not silently inherited; (5) cost encoding is
well-formed and matches the live pricing claims; the exact free set matches the
human's tier; (6) the T-456 dedup invariant test still passes and the fixture
renames/conventions hold; (7) run the task's Checks in the checkout and record
results.

## Read first

- `.agentsflower/tasks/T-460-catalog-live-devin-refresh.md` (contract under test, Result at ed65a7230a2c175836552401f4ee620554d3d4f6)
- `.agentsflower/docs/model-options.json` (the diff under review)
- `.agentsflower/tests/test_route.py` (`LIVE_DEVIN_CATALOG` fixture vs the catalog)
- `.agentsflower/docs/project-rules.md` (the 2026-12-08 amendment the catalog must encode)

## Allowed files

- `.agentsflower/tasks/.runtime/T-465.evidence/` (evidence output only; name files `T-465.*`)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_r*.py"` (in a checkout of ed65a7230a2c175836552401f4ee620554d3d4f6)

## Acceptance criteria

- R-01: [review] the diff stays inside Allowed files; no admission-gate, Jev-request or launch-path code changed; live `devin models list` is not re-queried inside tests (fixture only)
- R-02: [review] every devin option resolves to ids present in the captured live list; `model_by_effort` is tier-correct; no stale/absent ids remain; bare no-effort ids are unmapped and documented as such
- R-03: [review] every non-devin option is statically excluded (until + rule reference) and unreachable from both candidate generation and backup/failover selection - enumerate the mechanisms
- R-04: [review] floor/prefer/recommended/policy text are mutually consistent and faithful to the 2026-12-08 amendment (strict Devin-only, all live devin families eligible, free adequate preferred); the free set is exactly the human's tier
- R-05: [review] the fix is discriminating: the consistency tests fail pre-refresh and pass at the artifact (cross-check or reproduce); the T-456 invariant still holds

## Result

<!-- Result lines: keep `evidence:` last on a line, only claimed paths after it;
     every claimed path must sit inside `.agentsflower/tasks/.runtime/T-465.evidence/`
     and be named `T-465.*`. Never put bare `N/N` tokens on an `evidence:` line. -->
