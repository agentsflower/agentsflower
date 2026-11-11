# T-210: Fix installation and legacy migration

Role: developer
Tool: devin
Model: swe-2-max, effort=max
Routing exception: Human approved temporary Stage 9 repair on Devin swe-2-max on 2026-11-11 when Jev effort confidence is low.
Stage: 9
Depends on: T-212
Independent check: tester
Branch: t-210-fix-install-and-legacy-migration
Worktree: E:/Projects/AgentFlow/worktrees/t-210-fix-install-and-legacy-migration
Resume: none

## Goal

Implement the migration and initial-commit behavior after T-212 adds the
legacy entry guards. Preserve those guards and the empty-ledger dashboard
behavior of local 2.18.0. Use only isolated worktrees and disposable fixtures.

## Read first

- `.agentsflower/tools/install.py`
- `.agentsflower/tests/test_install.py`
- `.agentsflower/docs/project-rules.md`
- `CHANGELOG.md`

## Allowed files

- `.agentsflower/tools/install.py`
- `.agentsflower/tests/test_install.py`
- `.agentsflower/VERSION`
- `.agentsflower/state/decisions.md`
- `AGENTS.md`
- `CLAUDE.md`
- `CHANGELOG.md`
- `GUIDE.md`
- `GUIDE.ru.md`
- `RELEASE_NOTES.md`

## Do not touch

- `.agentsflower/tasks/`
- `.agentsflower/state/tasks.md`
- `.agentsflower/docs/project-plan.md`
- Existing installations, scheduled tasks, remotes, tags and publication.
- MCP config migration and provider behavior are separate work.

## Acceptance criteria

- [ ] I-01: Fresh install creates `.agentsflower` and an empty ledger. Dashboard builds before the first task. Existing product and project-owned files are preserved.
- [ ] I-02: The two early refusals from T-212 continue to work after migration is added. Dry-run changes no files.
- [ ] I-03: Legacy-only update moves the layout to `.agentsflower`, preserves project-owned state and task contents, updates entry points and ignores active `.runtime`. The second update is a no-op. Test an injected mid-migration failure and verify recovery without data loss.
- [ ] I-04: `--git-init` creates an initial commit containing the installed files while preserving and excluding unrelated files.
- [ ] I-05: Version, entry-point version block, changelog, migration instructions and dated decision entry agree. Mention the separate check of saved Windows and MCP paths after migration.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_install.py` - install and migration regressions.
- `git diff --check` - patch hygiene.
- Tester repeats the fresh, legacy-only, dual-layout and interrupted-update cases independently.

## Result
