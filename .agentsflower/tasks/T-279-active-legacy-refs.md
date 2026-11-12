# T-279: Active legacy references (F22c)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-279-active-legacy-refs
Worktree: E:/Projects/AgentFlow/worktrees/t-279-active-legacy-refs
Resume: none

## Goal

Dead `.agentflow`-era references survive in ACTIVE instruction files -
a worker following today's roles/commands/protocol docs can be sent to
paths that no longer exist (the layout is `.agentsflower/`). Fix only
references that are LIVE instructions: things a session actually reads
and acts on (roles, commands, the protocol, project rules, tool-routing,
README/entry instructions inside `.agentsflower/`). Keep: historical
records, planning docs explicitly marked as such, migration/compat
notes that intentionally document the old layout, and strings inside
code that are genuine legacy-layout identifiers.

Method, pinned: run `rg -n '\.agentflow' .agentsflower/roles
.agentsflower/commands .agentsflower/docs`. Decision rules are fixed, no
judgment calls: (1) every hit in `roles/` and `commands/` is
live-instruction -> fix to `.agentsflower/`; (2) in `docs/`, hits inside
these files are historical and must NOT be edited:
`stage9-orchestration-handoff.md`, `stage10-functional-repair-brief.md`,
`stage-revalidation.md` (it documents the layout change on purpose -
keep its examples verbatim), `improvement-plan.md`, `project-plan.md`,
`skills-ecosystem-catalog.md`, `skills-implementation-roadmap.md`,
`release-validation.md` ONLY where the line documents the old layout or
a past migration; (3) all other `docs/` hits are live-instruction -> fix.
List every changed line and every kept line (with its rule) in the
Result. The preserved T-231 contract at
`.agentsflower/tasks/T-231-audit-agentflow-occurrences.md` and its kept
worktree are reference taxonomy - do not delete them.

## Read first

- `.agentsflower/roles/`, `.agentsflower/commands/` (all files)
- `.agentsflower/docs/ai-handoff-protocol.md`, `project-rules.md`,
  `typesafe.md`, `graft.md`, `release-validation.md`,
  `stage-revalidation.md` (the live-instruction docs)
- `.agentsflower/README.md` if present
- `.agentsflower/tasks/T-231-audit-agentflow-occurrences.md` (taxonomy)

## Allowed files

- `.agentsflower/roles/`
- `.agentsflower/commands/`
- `.agentsflower/docs/ai-handoff-protocol.md`, `project-rules.md`,
  `typesafe.md`, `graft.md`, `release-validation.md`,
  `stage-revalidation.md`, `graft-integration-spec.md`
- `.agentsflower/README.md`

## Do not touch

- `GUIDE.md`, `GUIDE.ru.md`, `README.md` at repo root (T-277's scope),
  `.agentsflower/state/` (canonical memory), task files, code,
  remotes, pushes, deployment.
- Historical/planning docs (stage handoffs, roadmap, catalog, brief) -
  report them as historical in the Result, do not edit.
- `stage9-orchestration-handoff.md` (Stage 9 record - historical).

## Acceptance criteria

- [ ] L-01: Every live-instruction reference to the old `.agentflow`
  layout in scope resolves to `.agentsflower/`; no worker following the
  docs today hits a dead path.
- [ ] L-02: Historical records and intentional compat/migration notes
  are preserved unchanged (enumerated in the Result).
- [ ] L-03: The Result lists every changed line (file:line) for audit.
- [ ] L-04: `rg` sweep evidence in the Result proves no live ref remains.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
