# Release validation evidence

This note records what has actually been verified for the AgentFlow template test
suite and what still needs remote CI evidence. It exists so a green local run is
never presented as a green macOS run.

## Verification conventions

These rules decide what a release record may claim; the gate enforces the
artifact binding per task and this file carries the evidence.

- **The landed artifact is what gets verified.** A release candidate's final
  check runs on the SHA that actually lands on the main branch - the merge
  result, not the pre-merge SHA alone. A Tester verdict or review bound to a
  commit whose content the merge changed is stale evidence: the landed artifact
  gets a fresh Tester pass and a fresh review bound to its own SHA before the
  release record may call it verified. The gate binds `Independent check:
  tester` to the checked task's exact `Change` SHA and lets a `none - T-NNN`
  carrier pass only when the merge lands the referenced verified content
  unchanged; a merge resolution that edits anything needs that fresh check.
- **Local and remote CI evidence are different claims.** Every evidence line
  names its provenance: `local` (a suite run on a named machine, OS and Python)
  or `remote CI` (the workflow, the run id or URL, and the ref it ran on). A
  remote run that did not happen is written down as missing - "not run", with
  what would close the gap - never implied by a green local run, and a local
  pass is never written as remote CI evidence or as covering a remote-only
  matrix cell.

## What exists

- `.github/workflows/ci.yml` runs `python -m unittest discover -s .agentsflower/tests`
  on a matrix of `ubuntu-latest`, `macos-latest`, `windows-latest` crossed with
  Python `3.10`, `3.11`, `3.12` — nine test jobs, plus the `package` and `mcp`
  jobs below (thirteen jobs per run).
- Triggers: `push`, `pull_request`, and manual `workflow_dispatch`. The workflow is
  read-only (`permissions: contents: read`, `persist-credentials: false`), calls no
  models, and performs no deployment or publishing.
- `fail-fast: false`, so one failing cell does not hide results from the others;
  each job is bounded by `timeout-minutes: 20` (30 for the integration jobs).
- A second job `package` runs `python .agentsflower/tests/check_package.py` on
  `ubuntu-latest` and `windows-latest` (Python 3.12): it provisions `build`/`setuptools`
  into disposable venvs, builds the `agentsflower-sdlc` wheel and sdist, and exercises the
  installed CLI outside the source tree. The unit-test job stays stdlib-only and offline.
- A third job `mcp` (`needs: tests`) runs `python .agentsflower/tests/check_mcp.py` on
  `ubuntu-latest` and `windows-latest` (Python 3.12): it provisions the released `mcp` SDK
  (`>=2.3,<3`) and the packaged wheel into disposable venvs and drives a real stdio MCP
  session against an installed project. The core unit-test job stays stdlib-only and offline.
- `AGENTFLOW_MACHINE_STATE_DIR` is pointed into `${{ runner.temp }}`, so the machine
  registry is isolated per job and no real AgentFlow credentials or host machine
  state are touched. Platform-specific tests keep their existing skips
  (`@unittest.skipUnless` guards in `.agentsflower/tests/`); a skip is reported as a
  skip, not as a pass or a masked failure.

## Evidence status

- Local evidence so far: Windows (this development machine) and Linux (Docker),
  recorded in the task results and `known-issues.md`.
- Remote CI evidence: one run has executed — run `39026298541` on `main@50adf65`
  (2026-10-17). Result: all three `ubuntu-latest` test jobs and both
  `package` jobs passed; all three `windows-latest` and all three
  `macos-latest` test jobs exited 1 at `python -m unittest discover`; both
  `mcp` jobs were skipped by dependency (`needs: tests`). The failure is
  specific to the GitHub windows-2025/macos-arm64 runner environments — a
  local Windows 10 / Python 3.13 run reproduces green (204 tests) even with
  the CI environment — and the failing step logs need authenticated access to
  read. No green macOS result exists: do not claim macOS compatibility from
  this file or from a local Windows/Linux pass alone.

## F24b concrete candidate (T-284, 2026-12-11)

- Landed candidate: `71e1dddbd4321b8c98273b4fc6b4ce361d6f0e28`
  (`Merge T-483: Close lifecycle public-ledger evidence gap`). This is the
  product merge result that closed the local F24a evidence wave; later
  orchestration-memory commits do not change the validation target. Its tree is
  `797960cc867c309b64102d17c784dd2e41abecf5`, byte-identical to the tree used
  by the acceptance integrated check.
- Exact push/ref requiring explicit human consent: push that commit to `origin`
  (`https://github.com/agentsflower/agentsflower.git`) as
  `refs/heads/ci-candidate-71e1ddd` with
  `git push origin 71e1dddbd4321b8c98273b4fc6b4ce361d6f0e28:refs/heads/ci-candidate-71e1ddd`.
  The push event then runs `.github/workflows/ci.yml` on that exact commit; no
  other ref is the F24b candidate. No push, tag, publication, deployment, or
  manual Actions trigger is authorized before the human approves this exact ref.
- Local-pass evidence only: on this Windows 10 / Python 3.13 machine, T-483's
  acceptance verify #2 passed
  `python -m unittest discover -s .agentsflower/tests -p test_e2e_lifecycle.py`,
  `python -m unittest discover -s .agentsflower/tests` (967 tests, 0 failed,
  6 skipped), and `git diff --check` at artifact
  `fb1aa15557cef9696705110422c144aeb50994ac` with base
  `d976068cd013ecdc793876f9547409936ce0c408`; the integrated acceptance check
  passed the same commands against tree
  `797960cc867c309b64102d17c784dd2e41abecf5`, which is the tree of landed merge
  `71e1dddbd4321b8c98273b4fc6b4ce361d6f0e28`. T-467 and T-468 also passed their
  exact-SHA tester pairs and acceptance gates before their merges. All of this
  is local evidence, not remote CI evidence.
- Remote CI status for this candidate: not run (no authorized push or trigger;
  no run id/URL recorded). Every matrix cell is missing: nine `tests` cells
  (`ubuntu-latest`, `macos-latest`, `windows-latest` x Python `3.10`, `3.11`,
  `3.12`), two `package` cells, and two `mcp` cells. Missing cells are not
  skipped, passed, or remotely verified.
- Consent request recorded verbatim: "May I push 71e1dddbd4321b8c98273b4fc6b4ce361d6f0e28 to origin as refs/heads/ci-candidate-71e1ddd so the push trigger runs the CI matrix on that exact commit?"

## Stage 5 evaluation evidence (2.12.1-2.15.7)

Improvement-plan section 6 asks for reproducible scenarios and a migration
proof. What that work actually verified, and what it did not:

- **Locally verified (this machine, Windows 10 / Python 3.13):**
  `.agentsflower/tests/test_scenarios.py` drives the real `run_task.py`,
  `gate.py`, `accept.py`, `tick.py` and `ledger.py` in disposable git
  repositories through four named cases — a bug-fix task, a contract-change
  task (a passed verify does not carry to a moved artifact or a moved base),
  a quota/limit recovery and an interrupted-merge recovery — plus an
  `install.py --update` fixture proving open Task Files, ledger statuses and
  project-owned docs/settings survive an update byte-for-byte and stay
  operable under the new tools. The full suite
  (`python -m unittest discover -s .agentsflower/tests`) passes including these.
- **Simulation-only:** every worker in the scenario fixtures is a fake CLI
  script; no real model, account or provider is contacted. The provider-limit
  line, the hold expiry and the accept crash are simulated (marked `_simulated`
  in the test names). A real-platform launch variant exists but is skipped
  unless `AGENTFLOW_REAL_PLATFORM=1` — it is never faked. The migration proof
  covers a disposable fixture, not a production project; no external rollout
  has happened since the 2026-10-17 repository-only scope was set, and none
  is claimed.
- **Still needs remote CI:** a green `tests (windows-latest, ...)` and
  `tests (macos-latest, ...)` job on the new suite size. The recorded failure
  above (run `39026298541`) is an open evidence gap, unchanged by the local
  additions — local green never substitutes for those cells.

## Dashboard integration evidence (2.15.10, T-048)

- **Locally verified (this machine, Windows 10 / Python 3.13):** the wheel and
  the sdist-built package carry the roadmap dashboard assets
  (`dashboard/roadmap_template.html`, `roadmap.css`, `roadmap.js`) and no
  `dashboard/mockups/`; both install paths then install a disposable project
  and build `out/index.html`, `graph.html` and `roadmap.html` offline
  (`check_package.py`). `install.py --update` onto a fixture holding open
  tasks and a legacy `State:`/`Exit criteria:` plan preserves project-owned
  files byte-for-byte and the delivered `build.py` still parses the plan
  (`test_scenarios.py`); a fresh fixture install builds all three pages once
  the ledger exists (`test_install.py`). The full suite and
  `check_package.py` pass locally.
- **Not covered here:** browser review of the built pages (that evidence is
  T-109's), remote CI on the new suite size, and any macOS run - the recorded
  CI gap above is unchanged.

## How to obtain a green remote run (human steps)

1. Push a branch containing `.github/workflows/ci.yml` to
   `https://github.com/agentsflower/agentsflower` (or merge it into `main`):
   `git push origin <branch>`.
2. The `push` trigger starts a run automatically. To run it without a new push,
   open the repository on GitHub -> Actions -> "CI" -> "Run workflow" (manual
   dispatch); manual dispatch can use only a ref already present on the remote.
3. Read results: Actions -> select the run -> the jobs appear as
   `tests (<os>, Python <version>)`, `package integration (<os>)` and
   `mcp integration (<os>)`. A green run is evidence for that OS/Python
   cell; inspect any failed job's "Run unit tests" step log before deciding
   (log download needs repository access — anonymous API reads return 403).
4. Record the outcome (run URL, date, the ref it ran on, per-cell result - a cell
   that did not run is recorded as missing, not skipped) in the release task's
   Result or project memory. Only a green remote `tests (macos-latest, ...)` job
   on the landed artifact closes the macOS evidence gap.
