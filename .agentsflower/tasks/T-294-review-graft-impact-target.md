# T-294: Review graft impact target (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Verifies: T-258 @ 6f6b8057be6e458687dbe0d50b0f39631ff7e738
Independent check: none - independent reviewer

## Goal

Independent code review of T-258's artifact at the exact SHA
`6f6b8057be6e458687dbe0d50b0f39631ff7e738` in a fresh detached checkout.
This is REVIEW, not functional testing: read the diff closely and judge
scope fidelity, regression coverage quality, and hidden behavior.
Report findings; do not modify anything.

## Acceptance criteria

- [ ] R-01: Scope fidelity - every changed file is inside the task's
  Allowed list (graft.py + test_graft.py); nothing else changed.
- [ ] R-02: No weakened or deleted tests; new coverage asserts the
  actual argv (not just output shape) per target.
- [ ] R-03: The blast call now carries the file target in the graft
  CLI's documented form (verified against the graft spec/docs, not
  a guessed flag); symbol path unchanged.
- [ ] R-04: Error handling preserved: the classified failure shapes
  (missing graft, CLI error, bad target) are identical to before.
- [ ] R-05: No hidden behavior: no unrelated edits, no debug leftovers,
  no commented-out logic, no new network/destructive calls.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_graft.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_graft.py"` -> pass (13 ran: 13 passed / 0 failed) on detached HEAD 6f6b8057be6e458687dbe0d50b0f39631ff7e738, clean porcelain
- `git diff --check` -> pass (exit 0, no whitespace errors)
Criteria:
- R-01: pass - `git diff HEAD~1 --name-only` lists exactly `.agentsflower/tools/graft.py` and `.agentsflower/tests/test_graft.py`; `git show --stat HEAD` confirms 2 files (+52/-8); `git status --porcelain` empty; nothing else changed
- R-02: pass - test_graft.py diff is purely additive (+45 lines, zero deletions); existing test_graft_impact_symbol gained a stricter assertion on the exact argv `["callers","my_func","--depth","all","--json"]`; new tests assert the actual invoked argv via `mock_cmd.call_args[0][1]` / `call_args_list` per distinct file target (`src/app.py`, `src/a.py`, `src/b.py`), not just output shape; no test asserts the removed `["blast","--format","json"]` argv anywhere in .agentsflower/tests
- R-03: pass - read as "the file target reaches the graft CLI in a documented (not guessed) form; symbol path unchanged" because the literal reading is impossible: `graft blast --help` on installed graft 0.25.0 shows `[dir]` = "repository root" and "Blast radius of a diff" - blast is diff-only, there is NO documented file-target blast form (the spec's `impact <path>` -> `blast --format json` mapping is the stale premise behind the original bug). Verified against the real CLI, not docs alone: `graft --dir <rd> callers src/a.py --depth all --json` on a disposable 3-file fixture resolves a kind:"file" node and returns target-scoped hits [src/b.py#beta d1, src/c.py#gamma d2]; `callers src/b.py` returns [src/c.py#gamma] - distinct per-target results, not repo-wide; symbol target `callers beta --depth all --json` unchanged and byte-identical argv to the pre-fix symbol path
- R-04: pass - the code after `run_graft_cmd` in graft_impact is unchanged and the result dict `{ok, exit_code, target, data, raw}` is identical to before; run_graft_cmd untouched so missing graft still yields exit 1 with `[graft error] ...`; real CLI check: `callers src/missing.py` exits 1 with `no symbol`, matching the asserted failure shape in test_graft_impact_error_shape; classified failure shapes preserved
- R-05: pass - graft.py diff is 15 lines confined to graft_impact (is_path branch removed, docstring updated, single args line); no unrelated edits, no debug leftovers, no commented-out logic, no new network/destructive calls; neighboring suites unaffected: test_mcp_server.py 15 ran OK (5 skipped), test_studio.py 129 ran OK
New defects (outside the task):
- `.agentsflower/docs/graft.md` and `.agentsflower/docs/graft-integration-spec.md` still document `impact <path>` -> `blast --format json`; both are now stale (already flagged in the T-258 Result; doc updates were outside its Allowed files)
- `graft_blast_radius` still contains a "parse blast data" branch (`affected_files`/`files` keys) now unreachable via graft_impact; pre-existing dead parsing, harmless, belongs to T-259 wiring
- Behavior note: directory targets (e.g. `src`) now exit 1 `no symbol` instead of producing repo-wide blast output - a routing change vs the old code, but the old output was the defect under repair; verified on the real CLI
Cannot verify, needs:
- none
Proposed memory updates:
- graft-integration-spec addendum (seconds T-258's proposal): graft 0.25.0 `blast` is diff-only ([dir] = repository root, --base ref); file-scoped impact is `callers <file> --depth all`, which resolves kind:"file" nodes by path - verified live in this review
- known-issues (seconds T-258's proposal): on this host %TEMP% sits inside the C:\Users\Win10Pro git work tree, so temp fixtures need their own `git init` before git- or graft-dependent checks
