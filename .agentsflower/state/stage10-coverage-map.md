# Stage 10 coverage map — functional-repair pool

Authorized 2026-11-12 (human). Baseline main@927515c, 2.18.2.
53 seed leaves -> Developer IDs T-232..T-284 (seed order). Each accepted
Developer artifact additionally gets a fresh functional Tester AND a fresh
review-only tester on the same full SHA; their IDs are allocated at creation
and recorded in the Status column. Ledger rows are `blocked` until the
contract file exists and is assessed.

## Serialization groups (Allowed-files overlap => sequential)

- S-studio.py: T-232, T-233, T-234, T-235*, T-236*, T-243, T-244, T-245,
  T-246, T-247, T-250, T-260*, T-263, T-264, T-265, T-266, T-268*
- S-install.py: T-237, T-238, T-239, T-240, T-241
- S-run_task.py: T-249, T-252, T-253, T-257*, T-273, T-274*
- S-failover.py: T-255, T-256*, T-257*
- S-route.py: T-248*, T-254, T-256*
- S-gate.py: T-235*, T-259, T-275
- S-graft.py: T-258, T-259*, T-260*
- S-frontend (studio/*.html,js): T-261, T-262
- S-local_adapter: T-251, T-280*
- S-plan_route: T-267
- S-dashboard: T-268*, T-269, T-270, T-274*
- S-cli: T-242
- S-docs: T-277, T-278(orch), T-279
- S-meta: T-281, T-282
- S-skills: T-271, T-272 (different scripts, parallel-ok)
- S-e2e: T-283, T-284

* = spans multiple groups; serialized against every group it touches.

## Leaf register

| ID | Seed | Title | Anchors (Allowed scope) | Min acceptance (from brief) | Depends | Status |
|---|---|---|---|---|---|---|
| T-232 | F01a | Refuse conflicting task-pool IDs | studio.py register_task_pool + tests | existing ID + different contract refused pre-write; status/Result/SHA kept | - | blocked, contract pending |
| T-233 | F01b | Idempotent task-pool registration | studio.py register_task_pool + tests | identical repeat returns same IDs, no state reset | T-232 | blocked, contract pending |
| T-234 | F01c | Task-pool batch consistency | studio.py register_task_pool + tests | mid-batch error/concurrent requests leave no half-pool, dup IDs, divergent ledger | T-233 | blocked, contract pending |
| T-235 | F02a | Executable Checks for API-created tasks | studio.py, gate.py:commands + tests | parsed API task has nonempty commands; failing command refuses | - | blocked, contract pending |
| T-236 | F02b | Effort passthrough to launch | studio.py, gate.py:parse_model + tests | generator model+effort reach launch intact | T-235 | blocked, contract pending |
| T-237 | F03a | Preserve partial state on migration | install.py + tests | old ledger + Task Files stay active after migrating partial .agentsflower/state | - | blocked, contract pending |
| T-238 | F03b | Re-run interrupted migration | install.py + tests | conflicting data kept; error injection per step allows safe retry, no empty ledger | T-237 | blocked, contract pending |
| T-239 | F04a | MCP preflight before any write | install.py + tests | broken/foreign conflicting MCP config refused before git init, registration, AGENTS write | - | blocked, contract pending |
| T-240 | F04b | Recoverable install on write error | install.py + tests | write error leaves recoverable install; retry needs no user-file deletion | T-239 | blocked, contract pending |
| T-241 | F05a | Foreign staged files excluded | install.py + tests | initial commit contains only install files; prior index kept; no stray staged file committed | - | blocked, contract pending |
| T-242 | F05b | Git root for project new | cli.py:cmd_project + tests | standalone vs nested chosen explicitly; project new never silently uses parent repo | - | blocked, contract pending |
| T-243 | F06a | Full requirements extraction | studio.py _extract_discussion_items + tests | 8+ requirements not truncated to 6; each linked to a task | - | blocked, contract pending |
| T-244 | F06b | Selected product file scope | studio.py synthesize_tasks_from_chat + tests | unknown files not replaced by tools/studio.py/test_studio.py; uncertainty shown | T-243 | blocked, contract pending |
| T-245 | F06c | Draft vs real Jev assessment | studio.py synthesize_tasks_from_chat + tests | heuristic complexity never presented as confirmed assessment; real assessment required pre-exec | T-244 | blocked, contract pending |
| T-246 | F07a | Default worker model application | studio.py set_default_worker_model + tests | default applies to new task without explicit model respecting admission; explicit choice kept | - | blocked, contract pending |
| T-247 | F07b | Disabled models refused in chat | studio.py execute_chat_query + tests | disabled platform/model refused before external call | T-246 | blocked, contract pending |
| T-248 | F07c | Unified model admission policy | route.py, run_task.py, studio.py + tests | launch and backup honor project flags + supported backend identically | T-247 | blocked, contract pending |
| T-249 | F08a | Positive inference evidence | run_task.py resource_check + tests | empty stdout/echo/help exit 0 != access; correct response confirms | - | blocked, contract pending |
| T-250 | F08b | CLI JSON error in Studio chat | studio.py execute_chat_query + tests | JSON error with exit 0 -> error, not success, in history | T-249 | blocked, contract pending |
| T-251 | F08c | Local API response validation | local_adapter.py + tests | HTTP 200 with error/invalid completion != ok; Ollama/OpenAI success parsed | T-249 | blocked, contract pending |
| T-252 | F09a | Argument quoting | run_task.py split_args + tests | paths/profiles with spaces stay one arg on Windows+POSIX, no shell interp | - | blocked, contract pending |
| T-253 | F09b | Probe/worker profile parity | run_task.py resource_check + tests | account/profile/model/effort of probe match worker; secrets unlogged | T-252 | blocked, contract pending |
| T-254 | F10a | Jev top-level JSON type | route.py ask + tests | [], null, string, bad answers -> persisted failed + diagnosable refusal, no TypeError | - | blocked, contract pending |
| T-255 | F11a | Truthful failover reserve status | failover.py + tests | get_failover_status never declares cloud online unchecked; unknown/missing/held distinct | - | blocked, contract pending |
| T-256 | F11b | Unified reserve selection | failover.py, route.py, tick.py + tests | static table replaced by shared routing; unsupported local backend never offered | T-255 | blocked, contract pending |
| T-257 | F11c | Real context handover | failover.py, run_task.py + tests | switch message follows an actual supported transition with saved context | T-256 | blocked, contract pending |
| T-258 | F12a | Graft impact target | graft.py graft_impact + tests | two different files -> distinct targets; result about the named file | - | blocked, contract pending |
| T-259 | F12b | Graft wired into preflight | gate.py graft_blast_radius + tests | function reachable in the intended check, not dead code after main | T-258 | blocked, contract pending |
| T-260 | F12c | Graft analysis status | graft.py, studio.py + tests | missing/error graph != genuinely empty blast radius; fallback labelled | T-259 | blocked, contract pending |
| T-261 | F13a | Studio actions reachable | studio/index.html, studio/studio.js | synthesize button + search usable; real clicks reach the right APIs | - | blocked, contract pending |
| T-262 | F13b | Orphaned DOM bindings | studio/studio.js | unused handlers removed or bound to real elements; supported actions smoke-tested | T-261 | blocked, contract pending |
| T-263 | F14a | Studio HTTP responsiveness | studio.py run_studio + tests | long chat/Graft/build does not block GET status or navigation | - | blocked, contract pending |
| T-264 | F14b | Serialized Studio writes | studio.py + tests | project mutations serialized/atomic; concurrent reader never sees torn state | T-263 | blocked, contract pending |
| T-265 | F15a | Origin/Host enforcement | studio.py StudioHandler + tests | normal UI works; foreign origin refused pre-change; CORS not any-origin | - | blocked, contract pending |
| T-266 | F15b | Selected-project bounds | studio.py StudioHandler + tests | GET and POST equally bounded to registered projects; no foreign files | T-265 | blocked, contract pending |
| T-267 | F16a | No arbitrary pricing | plan_route.py lookup_model_pricing + tests | no invented 2.5 tariff/free SWE; price has source or unknown | - | blocked, contract pending |
| T-268 | F16b | Estimates vs measured spend | studio.py analytics, dashboard/build.py + tests | estimates separated from measurements; missing values stay N/A | T-267 | blocked, contract pending |
| T-269 | F17a | Complete dashboard snapshot | dashboard/snapshot.py + tests | snapshot covers index, graph, roadmap + consistent templates/CSS/JS | - | blocked, contract pending |
| T-270 | F17b | Safe snapshot restore | dashboard/snapshot.py + tests | corrupt snapshot refused before replacement; error leaves no mixed version | T-269 | blocked, contract pending |
| T-271 | F18a | MV3 CSP token rules | skills/chrome-extension-mv3/scripts/mv3_lint.py + tests | allowed wasm-unsafe-eval and connect-src https pass; forbidden script-src refused per Chrome docs | - | blocked, contract pending |
| T-272 | F19a | Meaningful JSON-LD scoring | skills/geo-seo-audit/scripts/geo_audit.py + tests | empty object not max-scored; arrays and @graph supported; score labelled heuristic | - | blocked, contract pending |
| T-273 | F20a | Real unlimited mode honored | run_task.py, launch configuration + tests | WORKER_TIMEOUT=0/TASK_TIMEOUT=0 -> deadline=null; stale 2400 never silently inherited | - | blocked, contract pending |
| T-274 | F20b | Vanished executor consistency | run_task.py, tick.py, dashboard + tests | gone/reused PID never shows running; state, leases, recovery consistent | T-273 | blocked, contract pending |
| T-275 | F21a | Review the landed SHA | gate.py, accept.py + tests | pass on old SHA does not certify merge-conflict resolution; new independent check required | - | blocked, contract pending |
| T-276 | F21b | Final-release verification | review contracts, release-validation doc + tests | fresh Tester+review check the full landed artifact; local vs remote CI distinguished | T-275 | blocked, contract pending |
| T-277 | F22a | Version + MCP doc accuracy | README.md, GUIDE.md, GUIDE.ru.md | badge, examples, real names, MCP mutability match code | - | blocked, contract pending |
| T-278 | F22b | Unambiguous current memory | state/current-step.md, state/handoff.md | current pointers/roles non-contradictory; old events kept as history | - | ORCHESTRATOR-OWNED (canonical memory), no worker contract |
| T-279 | F22c | Active legacy references | roles, commands, docs, runbook + T-231 materials | dead active refs fixed; history + compat kept; uses T-231 contract/taxonomy | - | blocked, contract pending |
| T-280 | F23a | Confirmed dead code removal | local_adapter.py, failover.py, UI + tests | proven-unused check_port/imports/vars/duplicate probes removed after consumer check | - | blocked, contract pending |
| T-281 | F23b | Stage-9 exception closed | runtime maintenance, project-rules.md | stage9-human-launch.py inert post-Stage-9; provision closed; audit records kept | T-280 | blocked, contract pending; schedule after all launches |
| T-282 | F23c | Completed-artifact cleanup | worktree + runtime inventory | each removal has owner, preserved commit, accepted replacement; active tasks/evidence kept | T-281 | blocked, contract pending; run near end |
| T-283 | F24a | End-to-end user checks | tests, Studio, CLI, MCP | Studio->Task File->Jev->worker->Tester->review->gate, retry/migration/recovery via normal entries | all leaves | blocked, contract pending |
| T-284 | F24b | Remote CI for concrete candidate | .github/workflows/ci.yml | after local readiness request exact push/ref; real matrix pass; local != remote claim | T-283 + human consent for remote action | blocked, contract pending |

## Tester / review pairing

- Functional tester: role tester, `Verifies: T-NNN @ <SHA>`, fresh session,
  detached checkout, reproduction evidence.
- Review-only tester: role tester, `Verifies: T-NNN @ <SHA>`, review criteria
  (scope fidelity, regression coverage, no weakened tests, no hidden
  behavior), fresh session, detached checkout.
- Both must pass on the SAME SHA before `accept.py`; any post-review change
  re-binds both to the new SHA.
