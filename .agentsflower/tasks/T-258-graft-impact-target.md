# T-258: Graft impact target (F12a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-258-graft-impact-target
Worktree: E:/Projects/AgentFlow/worktrees/t-258-graft-impact-target
Resume: none

## Goal

`graft_impact(repo_path, target)` silently drops the target when it looks
like a path: `is_path` selects `["blast", "--format", "json"]` WITHOUT any
file or diff argument, so two different file targets produce the same
repo-wide blast output and the result is not about the named file. Pass the
actual target to the blast call (the graft CLI's documented file/diff
blast form), keep the symbol path (`callers <symbol>`) unchanged, and make
the returned result demonstrably about the requested target. Check how the
graft CLI expects file blast arguments (run `graft blast --help` or read
its docs under `.agentsflower/docs/graft-integration-spec.md`) - do not
guess the flag shape.

## Read first

- `.agentsflower/tools/graft.py` (`graft_impact`, `run_graft_cmd`)
- `.agentsflower/docs/graft-integration-spec.md`
- `.agentsflower/tests/test_graft.py` if present, else graft test coverage
  locations

## Allowed files

- `.agentsflower/tools/graft.py`
- `.agentsflower/tests/test_graft.py`

## Do not touch

- `gate.py` (`graft_blast_radius` wiring is T-259), `studio.py` (status is
  T-260), other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] R-01: `graft_impact` with two DIFFERENT file targets issues two
  distinct graft calls, each carrying its own target - verifiable from the
  invoked argv, not just the output shape.
- [ ] R-02: The returned `data`/`raw` corresponds to the requested file
  (target-scoped blast, not repo-wide); a symbol target still uses
  `callers <symbol>` unchanged.
- [ ] R-03: Error path intact: nonexistent target, graft CLI error, and
  missing graft produce the same classified failure shape as before.
- [ ] R-04: Regression coverage executes nonzero cases asserting the
  per-target argv and per-target result.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_graft.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
