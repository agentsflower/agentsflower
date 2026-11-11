# Project Plan

Project: AgentFlow template.

## Goal

A small, tool-agnostic template that lets one Orchestrator and fresh worker sessions run a software project without losing state, with rules enforced by the tools.

Tasks are not listed here: they live in `state/tasks.md` with a `Stage` column. See `docs/ai-handoff-protocol.md`, "Planning levels".

## Roadmap

### Stage 9. AgentsFlower migration and execution reliability

Status: current.

Human approved the repair pool on 2026-11-11. Starting point: local
`main@68f1877` (2.18.0), with last available `origin/main@f2a0652` (2.17.0)
from `agentsflower/agentsflower`. The remote ref must be checked again when
network access is available. Existing Stage 8 work and records are preserved.

T-212 installer guards were independently verified by T-222 and merged at
`a9df6e9`. After the human requested a quicker repair, the remaining original
contracts T-210, T-211, T-213 through T-221 were superseded by T-223, which
retains their acceptance scope in 13 required criteria and one coherent patch
release. T-223 timed out with its partial core patch preserved. T-224 now
finished a core commit 7944218 which was rejected for incomplete confidence
handling and a watchdog failure. T-225 carries it into the complete repair
with explicit corrections and remaining runtime/distribution modules. The human explicitly
allows a temporary Stage 9 routing exception on
Devin swe-2-max when Jev effort selection is uncertain. The rest of the
launcher's checks, independent Tester, exact-SHA gate and acceptance remain.
No rollout to other projects is part of this stage.

Exit criteria: independent Tester and gate evidence for each Developer SHA;
passing GitHub Actions on the integrated revision; clean and legacy-upgrade
fixtures; a real Jev assessment, Developer, independent Tester and acceptance
cycle; verified Windows background start; migration notes for installed projects.

### Stage 8. Cross-Project Graph Rendering and Usage Analytics (2.18.0)

Status: closed.

Human approved on 2026-10-28. Fix graph rendering for projects whose project
metadata or task history contains legacy, sparse, or otherwise non-uniform
values, specifically Gemini to Word, AntiBrowser, and Transcript Youtube. Add
model/platform usage, aggregate time, dollar cost, and plan-versus-fact views.
Record compatibility behavior, release migration notes, and version 2.18.0.

Closed on 2026-11-04: integrated strict-routing, telemetry, and capacity
isolation landed through T-208/T-209; the full suite passed with 649 tests,
zero failures, and four skips.

Exit criteria: all three named project shapes render the graph without a blank
or broken view; model/platform usage, time, cost, and plan/fact views render
from available telemetry; missing telemetry degrades to explicit N/A/empty
states; focused regression tests and the full AgentFlow test suite pass; release
metadata is consistent at 2.18.0.

### Stage 7. AgentsFlower Studio, Multi-Project Gateway and Specialized Skills Ecosystem (2.17.0)

Status: closed.

Human approved the transition to Stage 7 and the Specialized Skills Ecosystem on 2026-10-23.
Closed on 2026-10-24: all 16 stage tasks `done`, `gate.py stage 7` PASS; the human declared
closure in commit b3b9bd2 and questions.md (2026-10-24). Next stage is new scope and waits
for human approval.
Focus areas:
- AgentsFlower Studio: modern Local Web UI (`.agentsflower/studio/`) with dark mode, glassmorphism, multi-project switching, Kanban task board, task creation wizard, and AST knowledge graph explorer.
- Graft AST Semantic Knowledge Graph (`@nanonets/graft` via WASM with auto-install and blast radius analysis).
- Specialized Skills Ecosystem: curated library in `.agentsflower/skills/` across 9 core engineering domains, starting with Domain 9 `geo-seo-audit`.
- Multi-project gateway and local model protocol.

Exit criteria: Studio local web server operates with zero pip dependencies; Graft auto-installs via npm --ignore-scripts without node-gyp; specialized skills pass deterministic validation suites; `install.py` deploys studio and skills to target workspaces.

### Stage 6. Public release and production upgrade (2.12.0)

Status: closed.

Human approved the task sequence on 2026-10-15. Specification:
[agentflow-production-roadmap.txt](agentflow-production-roadmap.txt).
Worker execution was subsequently authorized by the human; current readiness
and verification blockers are recorded in the ledger and state/current-step.md.
Stages 4 and 5 remain separate; their unfinished scope is not implicitly adopted.

Exit criteria: Python launcher parity and PowerShell compatibility; packaged
zero-dependency core CLI; optional SDK-based MCP with privileged tools off by
default; measured English dashboard metrics with marked demo data; CI on three
OSes and Python 3.10-3.12; English/Russian guides; accurate README; independent
clean-install and update verification. Conductor/autostart stays Windows-only.
The human performs push and GitHub publication.

### Stage 1. Team layer and launcher

Status: closed.

Exit criteria: roles, Task Files, ledger, launcher with preflight work on a live project (1.2.0).

### Stage 2. 2.0.0: enforcement, states, template vs project

Status: closed.

Exit criteria: P0-P4 of the FPF audit committed; sandbox checks pass; the branch is merged by the human.

### Stage 3. Pilot 2.0.0

Status: closed (Watermark Remover, 2.2.x-2.11.0, 48+ tasks).

Exit criteria: one real project updated with the "Update" procedure and a full task cycle run with the real tools; findings in `state/known-issues.md`.

### Stage 4. Upstream sync

Status: closed (bounded audit cycle, 2026-10-17; external rollout deferred).

The bounded drift audit and transfer of generalized findings into Stage 5
were completed (state/decisions.md, 2026-10-17). The latest repository-only
authorization excludes further external updates. Recurring cross-project
audits and rollout remain deferred rather than claimed complete.

Exit criteria: `upstream.py` drift reports from every installed project are reviewed periodically;
changes that flow upstream are generalized, released (CHANGELOG, VERSION, decisions.md) and rolled
out with `install.py --update`.

### Stage 5. Reliability and efficient project practices

Status: current.

Implementation sequence and acceptance criteria: [improvement-plan.md](improvement-plan.md).
Implementation was authorized on 2026-10-17. Lifecycle, recovery, completion
checks and bounded autonomy have accepted implementations. Routing enforcement,
instruction alignment and final evaluation remain; live task state is in the
ledger. The 2026-10-18 urgent watchdog repair precedes recovery of routing work.

Exit criteria: the scenarios in that plan pass, migration preserves open tasks,
and installer/migration behavior is validated in disposable AgentFlow fixtures.
(2026-10-17 boundary: repository-only scope - no external pilot rollout; that
criterion is deferred, not claimed.)
