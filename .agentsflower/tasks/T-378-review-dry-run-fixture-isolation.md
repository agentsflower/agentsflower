# T-T-378: Review dry-run fixture isolation (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-369 @ 83648cf93ca8ce1242992c227f896c4798220bc7
Independent check: none - independent reviewer

## Goal

Review-only verification of T-369's artifact at the exact SHA
`83648cf93ca8ce1242992c227f896c4798220bc7` in a fresh detached
checkout and session. Do not modify anything.

Read `git show 83648cf93ca8ce1242992c227f896c4798220bc7` and
judge:

- Mechanism: does `Path(self.tmp.name).resolve()` actually make
  the scratch path match the form the GIT_CEILING_DIRECTORIES
  pin uses on this host (8.3/short-name resolution)? Does the
  `GIT_*` scrub cover the pointer vars that bypass a ceiling
  (GIT_DIR, GIT_WORK_TREE, GIT_INDEX_FILE et al.) while keeping
  GIT_CEILING_DIRECTORIES itself?
- Correctness: the extended existing-repo test asserts the
  dry-run plan omits init/commit on a real repository; no test
  behavior outside the two named tests changed.
- Scope: test_install.py only; install.py byte-unchanged.
- Honesty: every Result claim matches the code; the
  "one transient tolerant-run failure" disclosure is accurate.
## Acceptance criteria

- [ ] R-01: Resolved-path scratch + env scrub provably isolate
  the fixture from enclosing repositories.
- [ ] R-02: GIT_CEILING_DIRECTORIES is preserved through the
  scrub while pointer vars are removed.
- [ ] R-03: Existing-repo dry-run assertion is real and nonzero.
- [ ] R-04: Diff scope is test_install.py only.
- [ ] R-05: No Result claim contradicts the code.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (clean, rc=0 in the detached 83648cf checkout; also clean on the commit range 83648cf^..83648cf)
Criteria:
- R-01: pass - checked: setUp pins GIT_CEILING_DIRECTORIES to str(Path(self.tmp.name).resolve()) (.agentsflower/tests/test_install.py:36) and the scratch is the same expression Path(self.tmp.name).resolve() / "dry" (line 488), so scratch and pin share one canonical path form - an 8.3/short-name TMPDIR cannot make the ceiling a silent no-match. Reproduced the probe on this host: with the pin set, `git -C <tmpchild> rev-parse --show-toplevel` returns 128; without the pin it returns C:/Users/Win10Pro (verified a real repo). The env scrub (lines 490-492) drops every GIT_* except the pin, so GIT_DIR/GIT_WORK_TREE/GIT_INDEX_FILE cannot name a HEAD directly and bypass the ceiling.
- R-02: pass - checked: `{k: v for k, v in os.environ.items() if not k.startswith("GIT_") or k == "GIT_CEILING_DIRECTORIES"}` plus patch.dict(clear=True) keeps only the pin among GIT_* (with the setUp's resolved value, since it reads the already-patched os.environ); all pointer vars are removed. All 29 test_install.py tests green under this env at the artifact.
- R-03: pass - checked: test_git_init_does_not_reinitialize_an_existing_repo lines 501-504 call install.install(self.repo, False, True, git_init=True) on the setUp's real repo (git init + commit at .agentsflower/tests/test_install.py:40-53) and assert no "git init"/"git commit" in dry.actions; both suppression paths exercised (toplevel==target blocks init, existing HEAD blocks commit). Non-vacuous: a regression planning either action on a real repo fails these assertions. Ran via discover -k test_git_init: 3 tests, OK.
- R-04: pass - checked: `git diff --name-only 83648cf^ 83648cf` lists only .agentsflower/tests/test_install.py (15+/3-, two hunks inside the two named tests); install.py absent from the diff, byte-unchanged.
- R-05: pass - checked: every Result claim matches the code and was reproduced: resolved-path scratch + pin form (probe: 128 with ceiling, C:/Users/Win10Pro without - exactly the claimed output); GIT_* scrub keeping the pin; the dry-run no-init/no-commit assertions; 29 passed / 0 failed reproduced (`python -m unittest discover -s .agentsflower/tests -p "test_install.py"` -> Ran 29 tests, OK); install.py byte-unchanged; verbatim full-suite tolerant check reproduced clean (rc=0, bad=[]). The eaf6b23 provenance claim checks out: eaf6b23 is the T-303 commit that added the ceiling pin to both setUps, and both earlier failure bases 787f042 and 263ae19 are ancestors of it. The "one transient tolerant-run failure" disclosure is honest and consistent with the documented Windows temp-fixture flake class (known-issues 2026-10-25 and 2026-10-26); this session's verbatim run was fully clean.
New defects (outside the task):
- none
Cannot verify, needs:
- nothing; review checkout left byte-identical (git status --porcelain empty after all runs)
Proposed memory updates:
- T-369's Result already proposes marking the 2026-11-13 known-issues entry for test_git_init_dry_run_creates_nothing repaired by 83648cf; this review confirms the artifact supports that closure.
