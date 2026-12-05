# T-T-382: Review safe snapshot restore (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-270 @ ac9176dc97fa8d8e79f69dcabbcd23d68d8b0cdc
Independent check: none - independent reviewer

## Goal

Review-only verification of T-270's artifact at the exact SHA
`ac9176dc97fa8d8e79f69dcabbcd23d68d8b0cdc` in a fresh detached
checkout and session. Do not modify anything.

Read `git show ac9176dc97fa8d8e79f69dcabbcd23d68d8b0cdc` and
judge:

- Atomicity: validation truly precedes every live write; the
  staging set is complete before the swap begins; backup
  captures both live sources and built pages.
- Rollback: on mid-apply or build error the restore puts back
  the COMPLETE old state - including removing files the failed
  apply created; no partial/new content can survive.
- Compatibility: valid restore and skip-missing notes behave
  exactly as T-269 defined; no behavior change on the happy
  path.
- Tests: the 4 new SnapshotTests drive real refusal and
  injected read/write/build errors with nonzero assertions.
- Scope: .agentsflower/dashboard/snapshot.py +
  test_dashboard.py only.
- Honesty: every Result claim matches the code.
## Acceptance criteria

- [ ] R-01: Refusal precedes all live writes; staging is
  complete before swap.
- [ ] R-02: Rollback restores complete old state including
  apply-created files.
- [ ] R-03: Happy-path and skip-missing behavior unchanged.
- [ ] R-04: Tests cover corrupt refusal + injected errors with
  nonzero assertions.
- [ ] R-05: Diff scope is the two allowed files; no Result claim
  contradicts the code.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (exit 0 on clean detached checkout at ac9176dc97fa8d8e79f69dcabbcd23d68d8b0cdc; commit itself also clean: `git diff --check ac9176dc~1 ac9176dc` exit 0 - .agentsflower/tasks/.runtime/T-382.evidence/checks-and-scope.txt)
Criteria:
- R-01: pass - checked: .agentsflower/tasks/.runtime/T-382.evidence/restore-code.txt - validation (`files` empty or `corrupt` non-file/zero-byte) sys.exits before `save("before-restore")`, before tmp creation, before any live write; staged loop copies the complete set into `.restore-*/staged` before the first `HERE/f` write; `old/` backup captures every replaced live source plus all 3 built pages; corrupt test proves zero live change and no `v*-before-restore` dir on refusal
- R-02: pass - checked: .agentsflower/tasks/.runtime/T-382.evidence/restore-code.txt - inner except restores each applied source via same-volume os.replace and unlinks ones with no old backup (apply-created files removed), identically for all PAGES; build.py writes only the 3 PAGES so no new content can survive; mid-apply (3rd write) and post-apply build failure tests assert complete previous content of every source and page
- R-03: pass - checked: .agentsflower/tasks/.runtime/T-382.evidence/snapshot-tests.txt - happy path performs identical operations and prints the same per-file "left unchanged" notes and "restored from"; only cosmetic delta is notes printing after the build instead of during the copy loop; T-269's test_restore_replays_version_and_notes_every_skipped_file passes unchanged (9/9 SnapshotTests)
- R-04: pass - checked: .agentsflower/tasks/.runtime/T-382.evidence/snapshot-tests.txt + unittest-807.txt - 4 new tests: corrupt refusal asserted with truthy (nonzero) SystemExit code on both variants, injected staging read OSError, mid-apply write error proven real by `len(applied) == 3`, post-apply CalledProcessError; full-content equality per file plus `.restore-*` cleanup checks; whole suite 807 ran, 0 failed, 6 skipped at this SHA
- R-05: pass - checked: .agentsflower/tasks/.runtime/T-382.evidence/checks-and-scope.txt and .agentsflower/tasks/.runtime/T-382.evidence/t270-result.txt - `git show --stat` touches exactly .agentsflower/dashboard/snapshot.py + test_dashboard.py (158 changed lines); every Result claim verified against code and reproduced suite output; Change SHA ac9176d matches checkout HEAD
New defects (outside the task):
- T-270 Result "Found, not fixed" line is garbled: it quotes the same path on both sides ("say .agentsflower/dashboard/snapshot.py; the file lives at .agentsflower/dashboard/snapshot.py"). The underlying observation is true - the task file's Read first/Allowed files say .agentsflower/tools/dashboard/snapshot.py, a path that does not exist - but the sentence as written is self-contradictory. Cosmetic Result wording bug, not an artifact defect.
Cannot verify, needs:
- none
Proposed memory updates:
- none
