# T-413: Verify selected-file scope (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-244 @ 8b51005611575b8a4272156d3963ee00793e3e5e
Independent check: none - independent verifier

## Goal

Independently verify T-244's artifact at the exact SHA
`8b51005611575b8a4272156d3963ee00793e3e5e` in a fresh
detached checkout and session. T-244 changed
compute_conversation_blast_radius to report file-like
tokens matching nothing as `unresolved` (no more default
studio.py graft probe seed) and synthesize_tasks_from_chat
to keep unresolvable selections literal in Allowed files
while flagging `scope_uncertain`, `unresolved_files` and a
`File scope UNCERTAIN` criterion.

Procedure, fixed: (1) read `git show
8b51005611575b8a4272156d3963ee00793e3e5e` - studio.py and
test_studio.py only; (2) run test_studio.py green; (3)
independently drive synthesize via a real endpoint POST
with a selection that resolves (e.g. a real file token) -
confirm allowed_files lands on that file; (4) drive it
with an unresolvable token - confirm allowed_files keeps
the literal token and the task carries scope_uncertain,
unresolved_files and the UNCERTAIN criterion; (5) drive a
fully unscoped discussion - confirm no fabricated
studio.py/test_studio.py defaults; (6) scan for any
remaining default-injection path on this code path.

## Acceptance criteria

- [ ] V-01: Resolved selections land verbatim; no SILENT default
  studio.py/test_studio.py fabrication - paths a canned demo
  discussion legitimately resolves may appear only when flagged
  scope_uncertain with the UNCERTAIN criterion.
- [ ] V-02: Unresolvable selections carry the three
  explicit uncertainty markers in the generated contract.
- [ ] V-03: Unscoped discussions fabricate no Allowed
  paths.
- [ ] V-04: New tests execute the real synthesize path,
  not mocks.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: partial
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (148 ran / 0 failed, 88.7s)
- `git diff --check` -> pass (empty output, exit 0)
Criteria:
- V-01: partial - independent real-endpoint POST ("1. Tighten ledger row parsing in ledger.py.") resolved verbatim to allowed_files [".agentsflower/tools/ledger.py", ".agentsflower/tests/test_approval.py"] (legit AST/caller association), scope_uncertain=false, no UNCERTAIN flag; however one default-injection path remains on this endpoint: an empty-body POST still yields contracts asserting .agentsflower/tools/studio.py and .agentsflower/tests/test_studio.py via the canned default discussion (studio.py lines 972-975, pre-existing since T-136), scope_uncertain=false, no uncertainty markers - so the "no fabrication anywhere" clause has one proven exception. evidence: .agentsflower/tasks/.runtime/T-413.evidence/T-413.synthesize_responses.json .agentsflower/tasks/.runtime/T-413.evidence/T-413.synthesize_driver.py
- V-02: partial - the unresolvable selection's own task carries all three markers (allowed_files keeps literal "web/billing_daemon.py", scope_uncertain=true, unresolved_files=["web/billing_daemon.py"], C-03 "File scope UNCERTAIN (web/billing_daemon.py); confirm Allowed files before dispatch."), but every single-item discussion also generates a companion task ("Add unit tests and gate verification for: ...") that inherits the same unresolvable literal in allowed_files with scope_uncertain=false, unresolved_files=[] and no UNCERTAIN criterion: the new `if f not in item_files` filter masks the re-detected token once it sits in the accumulated blast["affected_files"]. Repro: POST /api/task/synthesize {"project": <root>, "messages": [{"role": "user", "content": "1. Wire billing into web/billing_daemon.py."}]} -> tasks[1]. evidence: .agentsflower/tasks/.runtime/T-413.evidence/T-413.synthesize_responses.json
- V-03: pass - unscoped discussion POST ("1. Refine onboarding narrative tone.") -> both generated tasks have allowed_files=[], scope_uncertain=true and the C-03 "File scope UNCERTAIN (no product file resolved from the discussion)" criterion; no fabricated Allowed paths anywhere in the response. evidence: .agentsflower/tasks/.runtime/T-413.evidence/T-413.synthesize_responses.json
- V-04: pass - the three new tests drive real HTTP POSTs to a live studio.StudioHandler on an ephemeral port (StudioApiCase), hitting the real synthesize_tasks_from_chat and the real repo AST index; only the external graft sidecar call is stubbed to [] in two of them for determinism, and the resolved-selection test is fully unmocked; targeted rerun: 3/3 ok. evidence: .agentsflower/tests/test_studio.py .agentsflower/tasks/.runtime/T-413.evidence/T-413.checks.txt
New defects (outside the task):
- none observed beyond the two residual scope-honesty gaps folded into V-01/V-02 above (both sit on the verified code path).
Cannot verify, needs:
- nothing
Proposed memory updates:
- known-issues candidate: /api/task/synthesize empty request still fabricates confident studio.py/test_studio.py Allowed files via the canned default discussion (pre-existing since T-136); the T-244 fix removed the graft probe seed and the fallback_defaults injection but not this seed.
- known-issues candidate: companion "Add unit tests and gate verification" tasks mask scope_uncertain when their file token is already in the accumulated blast - generated pools can carry one confident bogus Allowed file.

## Result
Outcome: completed
Verdict: partial
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (150 ran / 0 failed, 94.7s)
- `git diff --check` -> pass (empty output, exit 0)
Criteria:
- V-01: partial - real-endpoint POST ("1. Tighten ledger row parsing in ledger.py.") resolved verbatim to allowed_files [".agentsflower/tools/ledger.py", ".agentsflower/tests/test_approval.py"] (legit importer association; test_ledger.py does not exist), scope_uncertain=false, no UNCERTAIN flag, no studio.py/test_studio.py defaults. Residual on the "anywhere" clause: an empty-body POST still lands .agentsflower/tools/studio.py + .agentsflower/tests/test_studio.py (+ test_quota_groups.py) in allowed_files via the canned default discussion (studio.py lines 972-976, pre-existing since T-136) - but every such task is now scope_uncertain=true with C-03 "File scope UNCERTAIN (no discussion supplied - synthesized demo scope)", so the fabrication is honestly flagged rather than silently asserted. evidence: .agentsflower/tasks/.runtime/T-413.evidence/T-413.attempt2.synthesize_responses.json .agentsflower/tasks/.runtime/T-413.evidence/T-413.attempt2.synthesize_driver.py
- V-02: pass - POST /api/task/synthesize "1. Wire billing into web/billing_daemon.py." -> both generated tasks (primary + "Add unit tests and gate verification" companion) keep the literal "web/billing_daemon.py" in allowed_files with scope_uncertain=true, unresolved_files=["web/billing_daemon.py"] and C-03 "File scope UNCERTAIN (web/billing_daemon.py)". Also verified the truncation edge: "1. Overhaul the legacy asynchronous checkout pipeline implementation thoroughly inside pkg/deep/checkout_handler.py." puts the token past char 72 (absent from the companion item text) yet the companion still carries all three markers via unresolved_seen/blast propagation. evidence: .agentsflower/tasks/.runtime/T-413.evidence/T-413.attempt2.synthesize_responses.json
- V-03: pass - unscoped POST ("1. Refine onboarding narrative tone.") -> blast affected_files=[], both tasks allowed_files=[], scope_uncertain=true, C-03 "File scope UNCERTAIN (no product file resolved from the discussion)"; no fabricated Allowed paths anywhere in the response (graft probe_targets now [] so the sidecar returns nothing). evidence: .agentsflower/tasks/.runtime/T-413.evidence/T-413.attempt2.synthesize_responses.json
- V-04: pass - all five new tests sit in TestTaskSynthesisAndPool(StudioApiCase) and drive real HTTP POSTs to a live StudioHandler on an ephemeral port, hitting the real synthesize_tasks_from_chat and real repo AST index; only the external graft sidecar call is stubbed to [] in three of them, the resolved-selection and empty-body tests are fully unmocked. Targeted reruns: 14/14 ok for -k test_synthesize_, plus isolated companion (2.0s) and empty_body (2.6s) runs ok. evidence: .agentsflower/tests/test_studio.py lines 1158-1290 .agentsflower/tasks/.runtime/T-413.evidence/T-413.attempt2.checks.txt .agentsflower/tasks/.runtime/T-413.evidence/T-413.attempt2.newtests.txt
New defects (outside the task):
- Mixed-scope discussions: an item with no file token inherits the whole-discussion blast as confident scope - POST "1. Tighten ledger row parsing in ledger.py. 2. Polish docs wording." gives task 2 allowed_files [".agentsflower/tools/ledger.py", ".agentsflower/tests/test_approval.py"] with scope_uncertain=false and no UNCERTAIN criterion (root cause: unchanged `or blast["affected_files"]` fallback at studio.py:986). Same scope-honesty class as T-244, pre-existing line.
- Residual default-injection scan: compute_conversation_blast_radius still defaults fallback_defaults=True with the studio.py/test_studio.py injector at studio.py:632-635, but both synthesize callers pass False and no other callers exist - dead on this path. The canned empty-body discussion (lines 972-976) remains the only seed producing studio.py/test_studio.py Allowed files, now flagged uncertain.
Cannot verify, needs:
- nothing
Proposed memory updates:
- known-issues candidate: /api/task/synthesize empty request still seeds studio.py/test_studio.py (+ associated test files) into Allowed files via the canned demo discussion (studio.py:972-976, since T-136); as of this commit every such task is flagged scope_uncertain with a "synthesized demo scope" criterion - consider emitting empty allowed_files for demo tasks instead.
- known-issues candidate: unscoped items in partially-scoped discussions inherit the whole-discussion blast with scope_uncertain=false (studio.py:986 `or blast["affected_files"]` fallback), so generated pools can still carry a confidently wrong Allowed scope.
## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (150 ran / 0 failed, 92.6s)
- `git diff --check` -> pass (empty output, exit 0)
Criteria:
- V-01: pass - independent real-endpoint POSTs at the exact SHA: resolved selections land verbatim ("run_task.py" -> [.agentsflower/tools/run_task.py, .agentsflower/tests/test_run_task.py]; two-item "gate.py"/"ledger.py" discussion scopes each task to its own resolved file), scope_uncertain=false, no UNCERTAIN flag. Both banned default-injection paths are dead on this endpoint: the studio.py graft probe seed is removed (probe_targets = targets[:1]) and the fallback_defaults injector is unreachable (both synthesize callers pass False; no other callers exist). studio.py/test_studio.py still appear in allowed_files on two remaining paths, neither a SILENT default fabrication: (1) the canned empty-body demo discussion (studio.py:972-976) - flagged scope_uncertain with the "no discussion supplied - synthesized demo scope" UNCERTAIN criterion, i.e. exactly the flagged case V-01's own carve-out ("may appear only when flagged scope_uncertain with the UNCERTAIN criterion") permits; (2) legitimate symbol/importer blast (word "metrics" -> route_report.py:200 -> studio.py importer at studio.py:57 -> test association), which is designed blast semantics, not a default seed. Reading note: this criterion reads two ways - attempts 1-2 marked it partial for the flagged demo seed; I read the carve-out as permitting flagged demo paths, so every clause is met and the residual is recorded under New defects. evidence: .agentsflower/tasks/.runtime/T-413.evidence/T-413.attempt3.synthesize_responses.json .agentsflower/tasks/.runtime/T-413.evidence/T-413.attempt3.probes.txt .agentsflower/tasks/.runtime/T-413.evidence/T-413.attempt3.synthesize_driver.py
- V-02: pass - unresolvable selections carry the three explicit markers on EVERY generated task: POST "1. Wire metrics export into svc/metrics_shipper.py." -> primary and "Add unit tests" companion both keep the literal token in allowed_files with scope_uncertain=true, unresolved_files=["svc/metrics_shipper.py"], C-03 "File scope UNCERTAIN (svc/metrics_shipper.py); confirm Allowed files before dispatch." Truncation edge re-verified with a different token: "...thoroughly inside pkg/deep/checkout_handler.py." puts the token past the companion's truncated item text, yet the companion still carries the trio via unresolved_seen/blast propagation. evidence: .agentsflower/tasks/.runtime/T-413.evidence/T-413.attempt3.synthesize_responses.json
- V-03: pass - fully unscoped POST ("1. Refine onboarding narrative tone.") -> both generated tasks allowed_files=[], scope_uncertain=true, C-03 "File scope UNCERTAIN (no product file resolved from the discussion)"; no fabricated Allowed paths anywhere in the response (graft probe_targets now []). evidence: .agentsflower/tasks/.runtime/T-413.evidence/T-413.attempt3.synthesize_responses.json
- V-04: pass - the five new tests sit in TestTaskSynthesisAndPool(StudioApiCase) and drive real HTTP POSTs to a live studio.StudioHandler on an ephemeral port, hitting the real synthesize_tasks_from_chat and the real repo AST index; only the external graft sidecar call is stubbed to [] in three of them, and the resolved-selection plus empty-body tests are fully unmocked. Isolated -k rerun: 5/5 ok (8.0s, real POST /api/task/synthesize 200 logged); whole file 150/150. evidence: .agentsflower/tests/test_studio.py lines 1158-1290 .agentsflower/tasks/.runtime/T-413.evidence/T-413.attempt3.checks.txt .agentsflower/tasks/.runtime/T-413.evidence/T-413.attempt3.probes.txt
New defects (outside the task):
- Mixed-scope discussions: an item with no file token inherits the whole-discussion blast as confident scope - POST "1. Tighten retry backoff in run_task.py. 2. Polish onboarding docs wording." gives task 2 allowed_files [.agentsflower/tools/run_task.py, .agentsflower/tests/test_run_task.py] with scope_uncertain=false and no UNCERTAIN criterion (unchanged `or blast["affected_files"]` fallback at studio.py:986; pre-existing line, same scope-honesty class as T-244, independently reproduces attempt-2 finding).
- Empty-body canned demo (studio.py:972-976, pre-existing since T-136) still emits .agentsflower/tools/studio.py + .agentsflower/tests/test_studio.py (+test_quota_groups.py) into allowed_files - now honestly flagged scope_uncertain with a "synthesized demo scope" criterion, so compliant with V-01's carve-out, but the field still asserts the default pair for a zero-selection request; consider emitting empty allowed_files for demo tasks.
- Dead code: compute_conversation_blast_radius keeps the fallback_defaults=True default and injector at studio.py:632-635; unreachable from synthesize (both callers pass False) and no other callers exist.
- Note for future scope audits: legitimate symbol/importer blast can pull studio.py/test_studio.py into CONFIDENT scope (verified: "1. Add metrics export to gate.py." -> allowed_files includes both, scope_uncertain=false); this is designed blast semantics, not a residual default seed - do not misread it as one.
Cannot verify, needs:
- nothing
Proposed memory updates:
- known-issues candidate: unscoped items in partially-scoped discussions inherit the whole-discussion blast with scope_uncertain=false (studio.py:986 `or blast["affected_files"]` fallback), so generated pools can still carry a confidently wrong Allowed scope.
- known-issues candidate: /api/task/synthesize empty request still seeds studio.py/test_studio.py (+ associated test files) into Allowed files via the canned demo discussion (studio.py:972-976, since T-136); as of 8b51005 every such task is flagged scope_uncertain with a "synthesized demo scope" criterion - consider empty allowed_files for demo tasks.
