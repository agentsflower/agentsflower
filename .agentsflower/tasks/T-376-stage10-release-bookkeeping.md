# T-376: Stage-10 release bookkeeping sweep (F25a)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-283
Independent check: tester
Branch: t-376-stage10-release-bookkeeping
Worktree: E:/Projects/AgentFlow/worktrees/t-376-stage10-release-bookkeeping
Resume: none

## Goal

The Stage-10 functional-repair pool merged many template-owned
changes without the bookkeeping AGENTS.md requires (a change to
the protocol, a role, a tool or the dashboard needs a
CHANGELOG.md entry, a `.agentsflower/VERSION` bump and a dated
`.agentsflower/state/decisions.md` entry; several workers flagged
exactly this in Found-not-fixed - e.g. T-269 dashboard,
T-354 route.py). Sweep the landed set and write the bookkeeping
once, honestly, at the pool tail.

Method, fixed: (1) enumerate the Stage-10 merge commits on main
(`git log --merges` from the Stage-10 work) and, for each, the
template-owned files it touched (`.agentsflower/tools`,
`.agentsflower/dashboard`, `.agentsflower/studio`, roles, docs,
protocol, installer); (2) write one dated CHANGELOG.md entry per
landed change (or grouped per coherent feature area where that
is clearly more accurate) describing what an installed project
must do on update - regenerate `.agentsflower/` via install.py /
apply migration notes; (3) bump `.agentsflower/VERSION` once for
the release (semver: patch+ per change class; a single bump
covering the release is correct, not one per task); (4) add the
dated decisions.md entries tying the bookkeeping to the tasks
and noting the pool-level batch exception (contracts did not
carry bookkeeping files in Allowed files - this is the recorded
deviation, not a silent skip); (5) README badge/version sync if
the badge format requires it (check README for `version-` badge).

## Read first

- `CHANGELOG.md` head - existing entry format
- `.agentsflower/VERSION`
- `.agentsflower/state/decisions.md` - entry format
- `.agentsflower/docs/project-rules.md` - template rules
- `git log --merges` Stage-10 range

## Allowed files

- `CHANGELOG.md`
- `.agentsflower/VERSION`
- `.agentsflower/state/decisions.md`
- `README.md` (badge only, if format requires)

## Do not touch

- Code, tests, contracts, state besides decisions.md, remotes.

## Acceptance criteria

- [ ] B-01: Every Stage-10 merge touching template-owned files is
  covered by a CHANGELOG entry with an installed-project
  migration note.
- [ ] B-02: VERSION bumped once for the release; README badge in
  sync if applicable.
- [ ] B-03: Dated decisions.md entry records the batch sweep and
  the contracts-did-not-carry-bookkeeping deviation.
- [ ] B-04: No claims of work that did not land; every cited
  merge SHA exists on main.

## Checks

- `python -c "import re,pathlib; v=pathlib.Path('.agentsflower/VERSION').read_text().strip(); assert 'version-'+v in pathlib.Path('README.md').read_text(encoding='utf-8'), 'README badge out of sync with VERSION'"`  # only if README carries a version badge; if not, this check is vacuous-pass
- `git diff --check`

## Result
