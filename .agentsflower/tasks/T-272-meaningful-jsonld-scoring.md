# T-272: Meaningful JSON-LD scoring (F19a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-272-meaningful-jsonld-scoring
Worktree: E:/Projects/AgentFlow/worktrees/t-272-meaningful-jsonld-scoring
Resume: 2892dcc68787f37bc5aa8a16993c0138d9ad8ad1

## Goal

Make the geo-seo-audit structured-data score honest. Today any JSON-LD
`dict` - including `{}` or an unrelated object - increments `valid_schemas`
and earns the full 25 points, while a top-level JSON-LD array or a
`{"@graph": [...]}` graph (the standard WordPress/entity-graph form) is
silently ignored. Score real schema entities only: a dict earns credit when
it carries a meaningful `@type` (directly or inside `@graph`); top-level
arrays of entities are supported; empty or typeless JSON-LD does not max the
category. Also present the composite score as the heuristic it is - the
output already has `notes`; label the score basis so a caller cannot read a
verified/trustworthy signal into a heuristic estimate.

## Read first

- `.agentsflower/skills/geo-seo-audit/scripts/geo_audit.py`
- `.agentsflower/skills/geo-seo-audit/SKILL.md`
- existing `.agentsflower/tests/test_geo*` files (if any) for test style

## Allowed files

- `.agentsflower/skills/geo-seo-audit/scripts/geo_audit.py`
- `.agentsflower/tests/test_geo_audit.py`
- `.agentsflower/skills/geo-seo-audit/SKILL.md`

## Do not touch

- Other skills, tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] J-01: An empty `{}` or typeless JSON-LD block does NOT earn the full
  structured-data score; a dict with a real `@type` does.
- [ ] J-02: Top-level JSON-LD arrays and `{"@graph": [...]}` entities are
  parsed and counted; entities inside `@graph` with real `@type`s earn
  credit.
- [ ] J-03: Invalid JSON-LD still degrades gracefully (parse-error note,
  reduced score, no crash); missing JSON-LD keeps the 0-score path.
- [ ] J-04: The reported score/verdict is labelled as a heuristic estimate
  (field, note, or doc wording) rather than presented as verified fact.
- [ ] J-05: Regression coverage in `test_geo_audit.py` executes nonzero
  cases for each criterion (positive entity, empty object, array, @graph,
  malformed).

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_geo_audit.py"`
- `python -c "import re,subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True); err=r.stderr or ''; bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err); ok=r.returncode==0 or (bad and len(bad)<=2 and set(bad) <= {'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing'}); sys.exit(0 if ok else 1)"`  # full suite; tolerates only the two documented pre-existing defects
- `git diff --check`

## Result
Outcome: completed
Change: 2892dcc68787f37bc5aa8a16993c0138d9ad8ad1 on t-272-meaningful-jsonld-scoring
Files:
- .agentsflower/skills/geo-seo-audit/scripts/geo_audit.py - new jsonld_entities() flattens top-level dicts, top-level arrays and @graph items; structured-data loop credits only entities with a truthy @type, notes typeless blocks; report gains score_basis "heuristic estimate..."; CLI score line labeled "(heuristic estimate)"
- .agentsflower/skills/geo-seo-audit/SKILL.md - scoring section states the composite score is a heuristic estimate; Structured Data row describes @type/@graph/array crediting
- .agentsflower/tests/test_geo_audit.py - new, 8 regression cases over the structured-data category
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_geo_audit.py"` -> pass (8 passed / 0 failed)
- `python -c "import re,subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True); err=r.stderr or ''; bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err); ok=r.returncode==0 or (bad and len(bad)<=2 and set(bad) <= {'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing'}); sys.exit(0 if ok else 1)"` -> pass (exit 0; inner suite has exactly one failure, test_install.InstallTests.test_git_init_dry_run_creates_nothing, inside the tolerated set; pre-existing environmental, reproduces identically on main - see Found, not fixed)
- `git diff --check` -> pass
Criteria:
- J-01: pass - {} and a typeless dict score 5/25, a dict with @type scores 25/25 (.agentsflower/tests/test_geo_audit.py)
- J-02: pass - top-level array of two @type entities and a {"@graph": [...]} block each score 25/25 with per-entity notes (.agentsflower/tests/test_geo_audit.py)
- J-03: pass - malformed JSON-LD logs "JSON-LD parse error", scores 5/25, no crash; missing JSON-LD keeps score 0 (.agentsflower/tests/test_geo_audit.py)
- J-04: pass - report field score_basis = "heuristic estimate from rule-based presence checks, not a verified quality measurement"; CLI header "(heuristic estimate)"; SKILL.md scoring section labels the basis
- J-05: pass - test_geo_audit.py executes 8 nonzero cases: positive entity, empty object, typeless object, array, @graph, malformed, missing, heuristic label
Found, not fixed:
- test_install.InstallTests.test_git_init_dry_run_creates_nothing fails on this machine on both this branch and main: %TEMP% sits inside the C:/Users/Win10Pro git repository, so `git -C <tmp> rev-parse --verify HEAD` succeeds for the dry-run target and install.py omits the planned "git commit" action. Environmental; install.py and test_install.py are outside Allowed files.
Proposed memory updates:
- known-issues.md: 2026-11-12 - test_git_init_dry_run_creates_nothing fails whenever %TEMP% is inside a git worktree (here C:/Users/Win10Pro); install.py plans the initial "git commit" from rev-parse of the target, which a dry run cannot isolate. Recheck if install.py learns to gate on an actually-empty repo.
