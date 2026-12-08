"""Assess the tool, model and reasoning effort for one task with TypeSafe AI (Jev), and enforce the
recorded assessment at every worker launch.

  python .agentsflower/tools/route.py T-007              # print the recommendation, persist the assessment
  python .agentsflower/tools/route.py T-007 --apply      # write Tool: / Model: into a task that has not started (high band)
  python .agentsflower/tools/route.py T-007 --confirm    # apply the persisted medium-band assessment (explicit confirmation)

Built to the TypeSafe documentation (https://docs.typesafe.ai, summary in .agentsflower/docs/typesafe.md); read it
before changing this file:
- state is an object with named fields, only what the decision needs, clipped well under the 32k-token state budget;
- one request asks three atomic questions in parallel - choices "option" (tool/model family) and "effort", plus a
  3-level score "complexity" - and code combines them deterministically;
- options are object criteria (`what`, `not_for`, `examples`), the project policy goes into the instructions;
- confidence bands: >= 0.9 act (`--apply` writes the task), 0.5-0.9 recommendation for the Orchestrator to confirm,
  < 0.5 no decision (decide by tool-routing.md); the Jev version is pinned (`jev_model` in the options file).

Options: `.agentsflower/docs/model-options.json` (project-owned):

  {"policy": "how to choose, in words (cost, free windows, independence)",
   "jev_model": "jev-1.13.0",
   "floor": {"option": "devin-swe-2", "effort": "high"},   # minimum permitted default, never a downgrade
   "prefer": ["devin"],                                   # CLI preference among adequate options only
   "recommended": {"high": ["devin-swe-2", "devin-gpt-6-sol"], ...},   # per-tier fallback order
   "options": {"<id>": {"tool": "codex|claude|agy|devin", "model": "...",
                        "efforts": ["low", "medium", "high"],
                        "model_by_effort": {"low": "model-low", "high": "model-high"},
                        "tier": "high",                   # effort-less models only: declared capability tier
                        "what": "what it is good at", "not_for": "what to keep away from it", "examples": ["..."],
                        "roles": ["developer", "tester"], "from": "YYYY-MM-DD", "until": "YYYY-MM-DD",
                        "max_complexity": 0|1|2, "escalate_to": "<id>", "quota_group": "..."}}}

An option outside its from/until window or not meant for the task's role is left out; a tester is kept off the
tool of the developer task it checks while another option remains - unless that tool is a configured preferred
CLI (`prefer`: independence is the fresh session on the isolated checkout, not a different CLI). The option
named exactly after its tool ('devin', 'agy', ...) is the CLI's own default-model descriptor: quota_groups and
cli_default_model resolve it for unmodelled launches and holds, but it is never a routing candidate - an
admitted launch binds a concrete option, and offering the descriptor next to that option splits every verdict
on the same underlying model (the T-456 tie).

Enforcement (the routing policy): every call persists an assessment record - schemaVersion 1, event
"assessment" - in .agentsflower/tasks/.runtime/T-NNN.route.json, bound to the task's requirementsHash
(header minus the routing fields Tool/Model/Backup/Routing exception/Resume). Its `status` is
  ok              an adequate option was selected under the ordering: preferred CLIs first, then the
                  rest - inside each group by Jev probability, the 'recommended' list for the assessed
                  tier ordering probability ties and unranked candidates;
  blocked         nothing adequate is usable (the record names why per option) - the launch waits;
  low-confidence  Jev answered below the low band - never admission evidence;
  failed          the assessment could not complete (no key, API error, no options file) - never evidence.
Launch admission (run_task.py, and tick.py's automatic launches): the latest assessment must exist, match
the current requirementsHash and be status ok with usable provenance, and the resolved identity after
env/CLI overrides (AGENTFLOW_<TOOL>_ARGS filtered by the task's Model line) must still meet the recorded
requirement - the same rule binds backups, retries and resumed attempts. Every entry (selection above,
launch, the Jev backup, Studio chat) also enforces the one project admission policy
(project_model_admission): project platform/model flags and the supported-backend set are honored
identically - including --manual launches, where the evidence gate is skipped but the policy is not.
The policy binds the resolved identity: an empty Model line runs the CLI's own default, resolved
through cli_default_model, and a post-gate pick (Studio's ollama auto-select) is rechecked before it
executes. Advisory paths that recommend without launching (shared_failover_candidates,
plan_route.recommend) do not carry project state and stay outside the policy by contract.
A `Routing exception: <reason>` header line is an explanatory note recorded with the admission; it
never substitutes for evidence and never admits a launch. Historical `human-exception` events stay in
existing route records as audit data.

Key: TYPESAFE_API_KEY, or a file named by AGENTFLOW_TYPESAFE_KEY_FILE (outside the repository); never printed or
stored. Base URL: TYPESAFE_BASE_URL (default https://api.typesafe.ai). Exit: 0 high band, 4 medium band (printed, not
applied), 3 no decision, 5 blocked. Every call prints and logs Jev's version, token usage and request id.
"""
import argparse
import glob
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import FLOW_ROOT, REPO_ROOT  # noqa: E402
import gate  # noqa: E402
import machine_capacity  # noqa: E402
import quota_groups  # noqa: E402

API = os.environ.get("TYPESAFE_BASE_URL", "https://api.typesafe.ai").rstrip("/") + "/v1/systemone"
OPTIONS = FLOW_ROOT / "docs" / "model-options.json"
JEV_MODEL = "jev-1.13.0"  # pinned: the bands below are set for this version (docs: Models)
HIGH, LOW = 0.9, 0.5      # docs: Confidence - act above 0.9, confirm 0.5-0.9, a person decides below 0.5
OK, NO_DECISION, MEDIUM, BLOCKED = 0, 3, 4, 5
CLI_TOOLS = ("codex", "claude", "agy", "devin")  # the launcher's managed CLIs (as run_task.TOOLS)
COMPLEXITY = [
    {"summary": "Small", "signals": "one area, clear steps, mechanical or well-trodden change, little risk"},
    {"summary": "Moderate", "signals": "several files within one feature, ordinary tests, known patterns"},
    {"summary": "Hard", "signals": "cross-cutting or architectural change, unfamiliar APIs, concurrency, security, "
                                   "subtle edge cases, or many interacting parts"},
]
EFFORT_ORDER = ["low", "medium", "high", "xhigh", "max", "ultra"]
EFFORT = {
    "low": {"what": "Light reasoning for quick, mechanical, low-risk work with clear steps",
            "examples": ["rename a field", "adjust one setting", "run a known check"]},
    "medium": {"what": "Normal reasoning for a clear, scoped implementation using familiar patterns",
               "examples": ["fix a contained bug", "add a small feature with tests"]},
    "high": {"what": "Deep reasoning for non-trivial debugging, several interacting files, or careful testing",
             "examples": ["trace a state bug", "change a feature across UI and backend"]},
    "xhigh": {"what": "Extra-high reasoning for ambiguous, cross-cutting, risky, or unfamiliar work",
              "examples": ["redesign a subsystem", "debug a subtle integration failure"]},
    "max": {"what": "Maximum reasoning for the hardest long-horizon work, security, or concurrency",
            "examples": ["resolve a systemic race", "plan and implement a risky migration"]},
    "ultra": {"what": "Ultra-high reasoning for exceptional tasks where exhaustive analysis is worth the cost",
              "examples": ["investigate a critical failure with several plausible root causes"]},
}


class NoDecision(Exception):
    pass


def api_key():
    if k := os.environ.get("TYPESAFE_API_KEY", "").strip():
        return k
    f = os.environ.get("AGENTFLOW_TYPESAFE_KEY_FILE", "").strip()
    if f and Path(f).exists():
        return Path(f).read_text(encoding="utf-8-sig").strip()
    raise NoDecision("no TypeSafe key: set TYPESAFE_API_KEY or AGENTFLOW_TYPESAFE_KEY_FILE")


def static_reason(o, role, avoid_tool, today):
    """Why an option is out regardless of the machine: role, tester independence or the from/until window."""
    if o.get("roles") and role not in o["roles"]:
        return f"not for role {role}"
    if avoid_tool and o.get("tool") == avoid_tool:
        return f"kept off {avoid_tool}: the checked task ran on it (tester independence)"
    if o.get("from", "0000") > today:
        return f"available from {o['from']}"
    if o.get("until", "9999") < today:
        return f"until {o['until']} has passed"
    return None


def cli_default_reason(name, o):
    """Why the option is never a routing candidate: the entry named after its tool describes the
    CLI's own default model - quota_groups (option_for/default_group) and cli_default_model resolve
    it for unmodelled launches and holds. An admitted launch must bind a recorded concrete option,
    and the descriptor next to that option is an ambiguous twin resolving to the same identity."""
    if name == o.get("tool"):
        return "the CLI's own default-model descriptor: not a routing candidate"
    return None


def cli_usable(tool, group=None):
    """Known CLI and quota state; account access may still fail at launch. A hold on the bare tool key
    stays tool-wide; a hold on '<tool>:<group>' blocks only that quota group."""
    if machine_capacity.limit_until(tool, group):
        return False
    if os.environ.get("AGENTFLOW_ROUTE_ASSUME_CLI_AVAILABLE") == "1":  # local API stand-in tests
        return True
    configured = os.environ.get(f"AGENTFLOW_{tool.upper()}", "").strip()
    if configured:
        return bool(glob.glob(configured)) if "*" in configured else (Path(configured).is_file() or shutil.which(configured) is not None)
    return shutil.which(tool) is not None


def live_reason(o):
    """Why the option is unusable right now (observed hold on its quota group, or no executable)."""
    end = machine_capacity.limit_until(o["tool"], o.get("quota_group"))
    if end:
        return f"limited until {end.strftime('%Y-%m-%dT%H:%M:%SZ')}"
    return None if cli_usable(o["tool"], o.get("quota_group")) else f"no {o['tool']} executable"


# One admission policy for every model entry point (T-248): launch (admission), Jev routing
# selection, the Jev backup (backup_ok) and Studio chat all refuse the same (tool, model)
# under the same project flags and the same supported-backend set - no entry admits what
# another refuses.
MANAGED_BACKENDS = CLI_TOOLS + ("ollama",)  # the managed CLIs plus the local Ollama runtime


def project_state(root=None):
    """The project's model admission flags (the Studio Model settings store):
    state/project-models.json inside the project's flow dir (`.agentsflower` or `.agentflow`
    under the root, else the root itself). Missing or unparsable state is an empty policy:
    nothing is deactivated."""
    root = Path(root) if root else REPO_ROOT
    flow = next((root / n for n in (".agentsflower", ".agentflow") if (root / n).is_dir()), root)
    try:
        state = json.loads((flow / "state" / "project-models.json").read_text(encoding="utf-8"))
        return state if isinstance(state, dict) else {}
    except (OSError, ValueError):
        return {}


def executable_backend(state, tool):
    """In the supported-backend set: a managed CLI/local runtime (CLI_TOOLS plus ollama) or a
    configured third-party provider whose last live probe succeeded."""
    if tool in MANAGED_BACKENDS:
        return True
    conf = (state or {}).get("providers", {}).get(tool)
    return isinstance(conf, dict) and conf.get("reachable") is not False


def project_model_admission(state, tool, model):
    """(ok, reason): the single policy every entry enforces. A platform or model the project
    deactivated, or a backend outside the supported set, is refused; everything else is in.
    An empty flag set admits, so absent state changes nothing."""
    tool, model = str(tool or ""), str(model or "")
    state = state or {}
    if not executable_backend(state, tool):
        return False, f"platform '{tool}' has no executable backend"
    if (state.get("platforms", {}).get(tool) or {}).get("enabled") is False:
        return False, f"platform '{tool}' is deactivated for this project"
    if model and (state.get("models", {}).get(tool, {}).get(model) or {}).get("enabled") is False:
        return False, f"model '{model}' on '{tool}' is deactivated for this project"
    return True, ""


def cli_default_model(tool):
    """The model a <tool> session runs when none is named - the 'model' the option
    named after the tool in model-options.json declares for the CLI's own default,
    '' when the catalogue names none. Launch admission and Studio chat resolve an
    empty Model line through it so the one policy sees the resolved identity."""
    _name, o = quota_groups.option_for(tool, None)
    return str((o or {}).get("model") or "")


def eligibility(options, role, avoid_tool, today, state=None):
    """(eligible, reasons): options offered to Jev now, plus why each remaining option is out. When the
    independence filter would leave a tester nothing, the avoided tool stays (as available() did). The
    option named after its tool is the CLI's default-model descriptor and is never a candidate.
    `state` (project_state()) applies the one project admission policy: a deactivated platform or
    model, or a backend outside the supported set, is out like a hold - before Jev ever sees it.
    A caller that passes no state skips the project policy: that is only for advisory consumers
    (the failover reserve list, plan recommendations) - every executable entry resolves the
    policy against project_state(), so their suggestions can still be refused at launch."""
    eligible, reasons = {}, {}
    for name, o in options.items():
        r = cli_default_reason(name, o) or static_reason(o, role, avoid_tool, today) or live_reason(o)
        if r is None and state is not None:
            ok, r = project_model_admission(state, o.get("tool"), o.get("model") or "")
            r = None if ok else r
        (reasons if r else eligible).__setitem__(name, r or o)
    if avoid_tool and not any(o.get("tool") != avoid_tool for o in eligible.values()):
        for name, o in options.items():
            if name in eligible or cli_default_reason(name, o):
                continue
            r = static_reason(o, role, None, today) or live_reason(o)
            if r is None and state is not None:
                ok, r = project_model_admission(state, o.get("tool"), o.get("model") or "")
                r = None if ok else r
            if r is None:
                eligible[name] = o
                reasons.pop(name, None)
    return eligible, reasons


def available(options, role, avoid_tool=None, today=None, state=None):
    """Options usable for the role right now - role, availability window, machine state, tester
    independence. Kept for the callers that need the bare dict; eligibility() also gives the reasons."""
    return eligibility(options, role, avoid_tool, today or date.today().isoformat(), state)[0]


def option_ceiling(o):
    """The highest effort tier the option can express; effort-less models sit at their declared 'tier'
    (or default_effort), else medium."""
    supported = [x for x in supported_efforts(o) if x in EFFORT_ORDER]
    if supported:
        return max(EFFORT_ORDER.index(x) for x in supported)
    declared = o.get("tier") or o.get("default_effort") or "medium"
    return EFFORT_ORDER.index(declared) if declared in EFFORT_ORDER else -1


def adequate_reason(o, required):
    """Why an option cannot meet the requirement, or None. Capability is capability/effort based -
    no universal ranking: the option qualifies when it can express a tier at or above the required
    effort and its complexity cap covers the assessed complexity."""
    cx, cap = (required or {}).get("complexity"), o.get("max_complexity")
    if cap is not None and cx is not None and float(cx) > float(cap) + 0.5:
        return f"complexity {cx:.2f} exceeds its cap {cap}"
    need = (required or {}).get("effort")
    if need and need in EFFORT_ORDER and option_ceiling(o) < EFFORT_ORDER.index(need):
        return f"needs effort >= {need}; this option reaches only {EFFORT_ORDER[option_ceiling(o)]}"
    return None


def resolve_requirement(o, required_effort):
    """(model, effort_flag, tier) this option must run to MEET the requirement, or (None, None, None)
    when it cannot reach it. Unlike nearest_effort this never resolves below the requirement."""
    supported = supported_efforts(o)
    if not supported:
        return o.get("model"), o.get("effort"), o.get("tier") or o.get("default_effort") or "medium"
    need = required_effort if required_effort in EFFORT_ORDER else \
        o.get("default_effort") if o.get("default_effort") in EFFORT_ORDER else "medium"
    higher = [x for x in supported if x in EFFORT_ORDER and EFFORT_ORDER.index(x) >= EFFORT_ORDER.index(need)]
    if not higher:
        return None, None, None
    tier = higher[0]
    by_effort = o.get("model_by_effort") or {}
    model = by_effort.get(tier, o.get("model"))
    effort = None if by_effort or o.get("effort_in_model") else tier
    return model, effort, tier


def recommended_order(cfg, required_effort):
    """The configured fallback order for an assessed requirement tier: 'recommended' maps an effort
    tier to an ordered option list, with 'default' when the tier names none. It never creates
    eligibility - it orders only the adequate candidates already selected for a task."""
    rec = cfg.get("recommended") or {}
    if not isinstance(rec, dict):
        return []
    return rec.get(required_effort) or rec.get("default") or []


def admission_order(candidates, cfg, probabilities, required_effort=None):
    """The policy order over adequate+usable options: preferred CLIs first, then the rest - inside
    each group by Jev probability, the configured 'recommended' list for the assessed tier ordering
    probability ties and unranked candidates, then name. CLI preference never ranks an inadequate
    option: this sorts only options that already meet the requirement."""
    prefer = cfg.get("prefer") or []
    rank = {name: i for i, name in enumerate(recommended_order(cfg, required_effort))}

    def key(name):
        o = candidates[name]
        return (0 if o.get("tool") in prefer else 1, -probabilities.get(name, 0),
                rank.get(name, len(rank)), name)
    return sorted(candidates, key=key)


def shared_failover_candidates(cfg, required_effort=None, complexity=None, role="developer",
                               avoid_tool=None, today=None):
    """The ordered failover/reserve candidate list - the single selection source a failover
    consumer shares with routing, instead of a second static table.

    Drawn from the same inputs admission_order and recommended_order use: cfg's 'options'
    catalogue, its 'prefer' CLIs and the 'recommended' per-tier order, the local cli_usable
    flags, and the held/limited bookkeeping tick.py records (machine_capacity.limit_until on
    each option's quota group - the same signal live_reason consults). `required_effort` is
    the tier a candidate must reach (None resolves to the project floor's effort - the
    minimum permitted default, never an override of a stated need); `complexity` applies
    declared max_complexity caps the same way. `role`/`avoid_tool` are the routing contract
    restrictions (role lists, tester independence).

    Returns {"required": ..., "candidates": [...], "excluded": {name: reason}}. 'candidates'
    lists the statically eligible, requirement-adequate options in admission order -
    preferred CLIs first, then the configured 'recommended' order for the tier, then name.
    Each entry carries:
      option, tool, model, effort, resolved_tier - the identity it would run to meet the
        requirement (its own ceiling when it is adequate only below the default tier);
      usable_locally - False the moment no executable or an observed hold rules it out;
      held_state / held_until - 'held' plus its reset time, or 'free';
      state / reason - T-255's honest vocabulary: 'held', 'missing' (no executable), or
        'unknown' (nothing rules it out and nothing was live-checked).
    'excluded' honestly reports every catalogued option the contract rules out (role,
    from/until window, below the requirement): those names are never candidates.

    Advisory only: this list deliberately does not apply the project admission policy
    (project flags and the supported-backend set) - it has no state to resolve. A
    deactivated platform/model it names is still refused where a launch is admitted
    (admission(), backup_ok()); the reserve suggestion itself is not an execution."""
    today = today or date.today().isoformat()
    eff = required_effort or (cfg.get("floor") or {}).get("effort")
    required = {"effort": eff, "complexity": complexity}
    eligible, excluded = {}, {}
    for name, o in (cfg.get("options") or {}).items():
        r = cli_default_reason(name, o) or static_reason(o, role, avoid_tool, today) \
            or adequate_reason(o, required)
        (excluded if r else eligible).__setitem__(name, r or o)
    candidates = []
    for name in admission_order(eligible, cfg, {}, eff):
        o = eligible[name]
        model, effort, tier = resolve_requirement(o, eff)
        if model is None and option_ceiling(o) >= 0:
            model, effort, tier = resolve_requirement(o, EFFORT_ORDER[option_ceiling(o)])
        end = machine_capacity.limit_until(o.get("tool"), o.get("quota_group"))
        held_until = end.strftime("%Y-%m-%dT%H:%M:%SZ") if end else None
        cli = cli_usable(o.get("tool"), o.get("quota_group")) if end is None else False
        candidates.append({"option": name, "tool": o.get("tool"), "model": model,
                           "effort": effort, "resolved_tier": tier,
                           "quota_group": o.get("quota_group"),
                           "usable_locally": bool(end is None and cli),
                           "held_state": "held" if end else "free", "held_until": held_until,
                           "state": "held" if end else "missing" if not cli else "unknown",
                           "reason": f"limited until {held_until}" if end
                                     else "" if cli else f"no {o.get('tool')} executable"})
    return {"required": required, "candidates": candidates, "excluded": excluded}


def criterion(o):
    """Object-form choice criterion (docs: Advanced structure): what / not_for / examples, plus the facts."""
    c = {"what": o.get("what") or o.get("describe", "")}
    if o.get("not_for"):
        c["not_for"] = o["not_for"]
    if o.get("examples"):
        c["examples"] = o["examples"]
    models = o.get("model_by_effort") or {}
    c["runs_on"] = o.get("tool") + (f" with model {o['model']}" if o.get("model") else "")
    if models:
        c["model_family"] = models
    efforts = supported_efforts(o)
    if efforts:
        c["supported_efforts"] = efforts
    for fact in ("cost", "latency", "context"):
        if o.get(fact):
            c[fact] = o[fact]
    if o.get("until"):
        c["available_until"] = o["until"]
    return c


def clip(text, n):
    text = " ".join(str(text).split())
    return text if len(text) <= n else text[:n - 1] + "…"


def task_state(t, text, routing_date=None):
    """Only what the decision needs, as named fields (docs: State)."""
    title = text.splitlines()[0].lstrip("# ").strip() if text else t["id"]
    task = {"id": t["id"], "title": clip(title, 200), "role": t["role"],
            "goal": clip(gate.section(text, "Goal"), 2000),
            "acceptance_criteria": [clip(a, 400) for a in t["acceptance"][:30]],
            "allowed_files": t["allowed"][:40], "checks": [clip(c, 200) for c in t["checks"][:20]]}
    if t.get("repos") and t["repos"] != [""]:
        task["repositories"] = t["repos"]
    return {"routing_date": routing_date or date.today().isoformat(), "task": task}


def questions(options, policy, recommended=None):
    rec_map = recommended if isinstance(recommended, dict) else {}
    criteria = {}
    for name, o in options.items():
        c = criterion(o)
        tiers = sorted((t for t, lst in rec_map.items()
                        if t != "default" and name in (lst or [])),
                       key=lambda t: EFFORT_ORDER.index(t) if t in EFFORT_ORDER else len(EFFORT_ORDER))
        if tiers:
            c["recommended_for"] = tiers
        criteria[name] = c
    return {
        "option": {"type": "choice",
                   "instructions": {"question": "Which option should take this task?",
                                    "project_policy": policy or "none",
                                    "note": "Options are alternatives; weigh the task against what each "
                                            "is for. recommended_for names the assessed effort tiers the "
                                            "project recommends the option for."},
                   "criteria": criteria},
        "complexity": {"type": "score",
                       "instructions": "How hard is this task for a capable software engineer?",
                       "criteria": COMPLEXITY},
        "effort": {"type": "choice",
                   "instructions": {"question": "How much reasoning effort does this task require?",
                                    "note": "Judge the task itself. Code maps this tier to the selected model's "
                                            "supported effort; prefer the cheaper tier when two are sufficient."},
                   "criteria": EFFORT},
    }


def ask(state, qs, key, jev_model, opener=urllib.request.urlopen, tries=3):
    data = json.dumps({"state": state, "model": jev_model, "questions": qs}).encode("utf-8")
    for i in range(tries):
        req = urllib.request.Request(API, data=data, method="POST",
                                     headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
        try:
            with opener(req, timeout=30) as r:
                d = json.loads(r.read())
                if not isinstance(d, dict):
                    raise NoDecision(f"TypeSafe answered HTTP 200 with a top-level "
                                     f"{type(d).__name__}, not an object")
                if not isinstance(d.get("answers"), dict):
                    raise NoDecision("TypeSafe answered HTTP 200 without an 'answers' object")
                return d["answers"], {"model": d.get("model"), "usage": d.get("usage"),
                                      "requestId": r.headers.get("x-typesafe-request-id")}
        except urllib.error.HTTPError as e:
            rid = e.headers.get("x-typesafe-request-id") if e.headers else None
            if e.code in (429, 529) and i + 1 < tries:  # docs: back off and retry on rate limit / overload
                time.sleep(2 * (i + 1))
                continue
            raise NoDecision(f"TypeSafe answered HTTP {e.code}" + (" (invalid key)" if e.code == 401 else "")
                             + (" (request rejected: see docs/typesafe.md)" if e.code == 422 else "")
                             + (f", request {rid}" if rid else ""))
        except (urllib.error.URLError, TimeoutError, KeyError, ValueError) as e:
            raise NoDecision(f"TypeSafe call failed: {type(e).__name__}")
    raise NoDecision("TypeSafe is busy (429/529)")


def supported_efforts(option):
    """Return effort tiers in canonical order; model_by_effort keys are concrete CLI variants."""
    values = option.get("efforts") or list((option.get("model_by_effort") or {}).keys())
    return [x for x in EFFORT_ORDER if x in values] + [x for x in values if x not in EFFORT_ORDER]


def _finite(v, lo, hi):
    """v is a real number inside [lo, hi] - never a bool, a string, NaN or infinity."""
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and lo <= v <= hi


def validate_answers(answers, eligible_names, meta):
    """Structural problems in Jev's response; [] = usable. Anything named here fails the assessment
    (status 'failed', never evidence): a malformed field would otherwise crash mid-selection or silently
    coerce, a missing answer object means the question was not decided at all, an unknown choice cannot
    be weighed, an answer asserting high confidence for a choice its own probabilities put at nearly
    nothing is incoherent, and a response without a request id has no provenance."""
    bad = []
    if not isinstance(answers, dict):
        return ["the response carries no 'answers' object"]
    opt = answers.get("option")
    if not isinstance(opt, dict):
        bad.append("the 'option' answer is missing or not an object")
    else:
        choice, conf, probs = opt.get("choice"), opt.get("confidence"), opt.get("probabilities")
        if choice is not None and choice not in eligible_names:
            bad.append(f"unknown option choice '{choice}'")
        if not _finite(conf, 0, 1):
            bad.append(f"option confidence {conf!r} is not a finite 0..1 score")
        if not isinstance(probs, dict) or not probs:
            bad.append("option probabilities are missing or not an object")
        else:
            off = [k for k, v in probs.items() if not _finite(v, 0, 1)]
            if off:
                bad.append(f"probability for '{off[0]}' is not a finite 0..1 score")
            elif choice is not None and _finite(conf, 0, 1) \
                    and conf - float(probs.get(choice, 0)) > 0.5:
                bad.append(f"option confidence {conf:.2f} contradicts a "
                           f"{float(probs.get(choice, 0)):.2f} probability for its own choice")
    for name, allowed, score_hi in (("effort", EFFORT_ORDER, None), ("complexity", None, 2.0)):
        a = answers.get(name)
        if a is None:
            bad.append(f"the '{name}' answer is missing")
            continue
        if not isinstance(a, dict):
            bad.append(f"the '{name}' answer is not an object")
            continue
        ch = a.get("choice")
        if allowed is not None and ch is not None and ch not in allowed:
            bad.append(f"unknown {name} choice '{ch}'")
        if score_hi is not None and a.get("score") is not None and not _finite(a["score"], 0, score_hi):
            bad.append(f"{name} score {a['score']!r} is not a finite 0..{int(score_hi)} score")
        if a.get("confidence") is not None and not _finite(a["confidence"], 0, 1):
            bad.append(f"{name} confidence {a['confidence']!r} is not a finite 0..1 score")
    if not (meta or {}).get("requestId"):
        bad.append("the response carries no TypeSafe request id: provenance is required")
    return bad


def band(conf):
    return "high" if conf >= HIGH else "medium" if conf >= LOW else "low"


def decision_confidence(sel_prob, n):
    """The confidence the SELECTED candidate's own Jev probability supports for an automatic decision:
    the TypeSafe band formula (p - 1/n) / (1 - 1/n) - uniform odds score 0, certainty scores 1 -
    floored at the medium band: a policy pick Jev priced at ~nothing is confirmed-not-automatic
    (the explicit --confirm stays the way in), never a dead pick. `n` is the priced-outcome count,
    at least 2 (a pick the answer never priced scores below the floor either way)."""
    n = max(int(n), 2)
    return max(LOW, (float(sel_prob) - 1.0 / n) / (1.0 - 1.0 / n))


def set_header(path, tool, model, effort, backup=None):
    text = Path(path).read_text(encoding="utf-8")
    head, sep, rest = text.partition("\n## Result")
    head = re.sub(r"(?m)^Tool:[^\n]*$", f"Tool: {tool}", head, count=1)
    model_line = f"Model: {model}" + (f", effort={effort}" if effort else "") if model else None
    if re.search(r"(?m)^Model:", head):
        head = re.sub(r"(?m)^Model:[^\n]*\n?", (model_line + "\n") if model_line else "", head, count=1)
    elif model_line:
        head = re.sub(r"(?m)^(Tool:[^\n]*\n)", rf"\1{model_line}\n", head, count=1)
    head = re.sub(r"(?m)^Backup Tool:[^\n]*\n?|^Backup Model:[^\n]*\n?", "", head)
    if backup:
        backup_tool, backup_model, backup_effort = backup
        backup_line = f"Backup Tool: {backup_tool}\n"
        if backup_model:
            backup_line += f"Backup Model: {backup_model}" + (f", effort={backup_effort}" if backup_effort else "") + "\n"
        head = re.sub(r"(?m)^(Stage:[^\n]*\n)", backup_line + r"\1", head, count=1)
    Path(path).write_text(head + sep + rest, encoding="utf-8", newline="\n")


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _config():
    if not OPTIONS.exists():
        raise NoDecision(f"no {OPTIONS.relative_to(FLOW_ROOT.parent).as_posix()}")
    try:
        cfg = json.loads(OPTIONS.read_text(encoding="utf-8-sig"))
    except ValueError as e:
        raise NoDecision(f"cannot read {OPTIONS.name}: {e}")
    return cfg


def _required(jev_effort, complexity, cfg):
    """The launch-binding requirement: Jev's effort is a floor-adjusted minimum - the project floor
    lifts it, never lowers it."""
    need = None
    floor_eff = (cfg.get("floor") or {}).get("effort")
    for e in (jev_effort, floor_eff):
        if e in EFFORT_ORDER and (need is None or EFFORT_ORDER.index(e) > EFFORT_ORDER.index(need)):
            need = e
    return {"effort": need, "complexity": complexity}


def _floor_record(cfg):
    spec = cfg.get("floor") or {}
    name = spec.get("option")
    o = (cfg.get("options") or {}).get(name or "", {})
    model, _effort, tier = resolve_requirement(o, spec.get("effort")) if o else (None, None, None)
    return {"option": name, "tool": o.get("tool"), "model": model, "effort": spec.get("effort"),
            "resolvedModel": model, "resolvedTier": tier} if name else None


def route(tid, apply=False, opener=urllib.request.urlopen, today=None):
    """Assess the task and persist the record a launch is admitted on. The assessment is written
    whenever the Task File parses - including failed and blocked outcomes - because silence here
    would read as 'not assessed', which is itself a refusal."""
    t = gate.parse(tid)
    text = Path(t["file"]).read_text(encoding="utf-8-sig")
    today = today or date.today().isoformat()
    rec = {"event": "assessment", "schemaVersion": 1, "task": tid, "at": now_iso(), "source": "jev",
           "requirementsHash": gate.requirements_hash(text), "role": t["role"],
           "status": "failed", "error": None, "applied": False}
    try:
        cfg = _config()
        avoid = None
        if t["role"] == "tester":
            avoid = gate.field(gate.header(Path(t["checked"]["file"]).read_text(encoding="utf-8-sig")), "Tool")
            if avoid in (cfg.get("prefer") or []):
                avoid = None  # a preferred CLI stays eligible: independence is the isolated checkout
        all_options = cfg.get("options", {})
        state = project_state()
        eligible, excluded = eligibility(all_options, t["role"], avoid, today, state)
        rec["excluded"] = excluded
        rec["eligibleOptions"] = sorted(eligible)
        if not eligible:
            rec["status"] = "blocked"
            rec["required"] = _required(None, None, cfg)
            rec["blocked"] = f"no option is eligible or usable today for a {t['role']} task"
            _log(tid, rec)
            print(f"{tid}: blocked - {rec['blocked']}: " +
                  "; ".join(f"{k}: {v}" for k, v in list(excluded.items())[:6]))
            return BLOCKED
        answers, meta = ask(task_state(t, text, today),
                            questions(eligible, cfg.get("policy", ""), cfg.get("recommended")),
                            api_key(), cfg.get("jev_model", JEV_MODEL), opener)
    except NoDecision as e:
        rec["error"] = str(e)
        _log(tid, rec)
        print(f"{tid}: assessment failed: {e}")
        return NO_DECISION
    rec["jev"] = meta
    rec["requestId"] = meta.get("requestId")
    problems = validate_answers(answers, set(eligible), meta)
    if problems:
        rec["status"] = "failed"
        rec["error"] = "invalid Jev response: " + "; ".join(problems)
        _log(tid, rec)
        print(f"{tid}: assessment failed: {rec['error']}")
        return NO_DECISION
    opt, cx = answers["option"], answers.get("complexity", {})
    effort_answer = answers.get("effort", {})
    option_conf = float(opt.get("confidence", 0))
    effort_conf = float(effort_answer.get("confidence", 0)) if effort_answer else None
    probs = dict(sorted(opt.get("probabilities", {}).items(), key=lambda kv: -kv[1]))
    margin = sorted(probs.values(), reverse=True)
    margin = margin[0] / margin[1] if len(margin) > 1 and margin[1] else None
    cx_score = float(cx.get("score", 0)) if cx else None
    required = _required(effort_answer.get("choice"), cx_score, cfg)
    inadequate, candidates = {}, {}
    for name, o in eligible.items():
        r = adequate_reason(o, required)
        (inadequate if r else candidates).__setitem__(name, r or o)
    order = admission_order(candidates, cfg, probs, required["effort"])
    # Options that meet the requirement but cannot run now: the resource reason a blocked launch waits on.
    # The resolved identity passes the same admission policy the other entries enforce: a
    # deactivated platform/model or unsupported backend cannot serve even when adequate and
    # unheld - the same refusal launch, backup and chat produce under these flags.
    held = {}
    for name in list(order):
        o = candidates[name]
        admissible, why = project_model_admission(state, o.get("tool"),
                                                resolve_requirement(o, required["effort"])[0] or "")
        if admissible:
            continue
        order.remove(name)
        held[name] = why
    for name, o in all_options.items():
        if name in candidates or name in inadequate:
            continue
        if cli_default_reason(name, o) or static_reason(o, t["role"], avoid, today) \
                or adequate_reason(o, required):
            continue
        if live_reason(o):
            held[name] = live_reason(o)
    choice = order[0] if order else None
    jev_choice = opt.get("choice")
    needs_effort = bool(choice and supported_efforts(candidates[choice]))
    conf = min(option_conf, effort_conf) if needs_effort and effort_conf is not None else option_conf
    if choice and conf < LOW:
        for alt in order[1:]:
            alt_needs_effort = bool(supported_efforts(candidates[alt]))
            alt_conf = min(option_conf, effort_conf) if alt_needs_effort and effort_conf is not None else option_conf
            if alt_conf >= LOW:
                choice = alt
                conf = alt_conf
                needs_effort = alt_needs_effort
                break
    # the decision's confidence is the SELECTED candidate's own probability: when the policy order
    # picks a different option than Jev named, option_conf priced another answer and must not be
    # borrowed - the pick's own price bounds the automatic band, floored at medium so an explicit
    # --confirm remains the way in (T-215 A-01). A pick matching Jev's choice keeps the reported
    # (already coherence-validated) confidence.
    sel_prob = float(probs.get(choice, 0)) if choice else 0.0
    sel_cap = 1.0
    if choice and choice != jev_choice:
        sel_cap = decision_confidence(sel_prob, len(probs))
        conf = min(conf, sel_cap)
    selected, sel_model, sel_effort, sel_tier = None, None, None, None
    if choice:
        o = candidates[choice]
        sel_model, sel_effort, sel_tier = resolve_requirement(o, required["effort"])
        selected = {"option": choice, "tool": o.get("tool"), "model": sel_model,
                    "effort": sel_effort, "resolvedEffort": sel_tier}
    backup = None
    if choice:
        for name in order:
            if name != choice and candidates[name].get("tool") != candidates[choice].get("tool"):
                bm, be, bt = resolve_requirement(candidates[name], required["effort"])
                backup = {"option": name, "tool": candidates[name].get("tool"), "model": bm,
                          "effort": be, "resolvedEffort": bt, "probability": probs.get(name)}
                break
    if not choice:
        rec["status"] = "blocked"
        rec["blocked"] = f"no option meets the requirement (effort >= {required['effort'] or '-'})"
        reasons = [f"{n}: {w}" for n, w in inadequate.items()] + [f"{n}: {w}" for n, w in held.items()]
        if reasons:
            rec["blocked"] += "; " + "; ".join(reasons[:6])
    elif conf < LOW:
        rec["status"] = "low-confidence"
    else:
        rec["status"] = "ok"
    if choice == jev_choice:
        reason = "meets the requirement"
    elif jev_choice in inadequate:
        reason = f"{jev_choice} is below the requirement ({inadequate[jev_choice]})"
    elif jev_choice in held:
        reason = f"{jev_choice} is held ({held[jev_choice]}); {choice} is the adequate pick"
    elif jev_choice in candidates:
        if order and choice != order[0]:
            reason = f"{order[0]} has low confidence; rotated to {choice} ({conf:.2f})"
        else:
            pc, pj = probs.get(choice, 0), probs.get(jev_choice, 0)
            if pc > pj:
                reason = f"Jev ranks {choice} above {jev_choice} among adequate options"
            elif pc < pj:
                reason = f"{jev_choice} is adequate; the policy order prefers {choice}"
            else:
                rank = {n: i for i, n in enumerate(recommended_order(cfg, required["effort"]))}
                reason = (f"{jev_choice} is adequate; the recommended order breaks the tie for {choice}"
                          if rank.get(choice, -1) != rank.get(jev_choice, -1)
                          else f"{jev_choice} is adequate; a name-order break of the tie gives {choice}")
    elif jev_choice:
        reason = f"{jev_choice} is not eligible ({excluded.get(jev_choice, 'unconfigured')}); {choice} is the pick"
    else:
        reason = "Jev named no option; the policy order selected"
    if choice and choice != jev_choice and sel_cap < HIGH:
        reason += f"; Jev priced it {sel_prob:.2f}: not an automatic choice"
    rec.update({"floor": _floor_record(cfg), "prefer": cfg.get("prefer") or [],
                "recommended": recommended_order(cfg, required["effort"]),
                "required": required, "inadequate": inadequate, "adequateHeld": held,
                "candidates": order, "jevChoice": jev_choice, "choice": choice,
                "probabilities": probs, "confidence": conf, "band": band(conf),
                "selectedProbability": probs.get(choice) if choice else None,
                "optionConfidence": option_conf, "effortConfidence": effort_conf,
                "jevEffort": effort_answer.get("choice"), "complexity": cx_score,
                "complexityConfidence": cx.get("confidence"),
                "complexityPolicy": "binding where an option declares max_complexity "
                                    "(the option is inadequate above its cap); advisory otherwise",
                "selectionReason": reason,
                "selected": selected, "tool": (selected or {}).get("tool"), "model": sel_model,
                "effort": sel_effort, "resolvedEffort": sel_tier, "backup": backup,
                "backupChoice": (backup or {}).get("option"), "backupTool": (backup or {}).get("tool"),
                "backupModel": (backup or {}).get("model"), "backupEffort": (backup or {}).get("effort"),
                "backupProbability": (backup or {}).get("probability"),
                "availability": {"at": rec["at"], "source": "cli executables + observed limits (machine registry)"}})
    print(f"{tid}: {choice or '-'} -> Tool: {(selected or {}).get('tool')}"
          + (f", Model: {sel_model}" + (f", effort={sel_effort}" if sel_effort else "") if sel_model else ""))
    effort_text = (f"; effort {effort_answer.get('choice')} -> {sel_tier} (confidence {effort_conf:.2f})"
                   if needs_effort and effort_conf is not None else "")
    print(f"  option confidence {option_conf:.2f}" + (f", top/second {margin:.1f}x" if margin else "")
          + effort_text + f"; overall {conf:.2f} ({band(conf)})"
          + f"; complexity {cx_score or 0:.2f} of 2 (confidence {float(cx.get('confidence', 0)):.2f})"
          + f"; required effort >= {required['effort'] or '-'}")
    for k, v in sorted(probs.items(), key=lambda kv: -kv[1])[:5]:
        print(f"  {v:.2f}  {k}")
    if choice and choice != jev_choice:
        print(f"  {reason}" + (f": escalated to {choice}" if jev_choice in inadequate else ""))
    if backup:
        print(f"  backup {backup['option']} -> Tool: {backup['tool']}"
              + (f", Model: {backup['model']}" if backup["model"] else ""))
    u = meta.get("usage") or {}
    print(f"  TypeSafe {meta.get('model')}: {u.get('input_tokens', '?')} in / {u.get('output_tokens', '?')} out tokens,"
          f" request {meta.get('requestId') or '-'}")
    if rec["status"] == "blocked":
        print(f"  blocked: {rec['blocked']}")
        _log(tid, rec)
        return BLOCKED
    if rec["status"] == "low-confidence":
        print("  low confidence: no decision; decide by tool-routing.md")
        _log(tid, rec)
        return NO_DECISION
    if conf < HIGH:
        print("  medium confidence: the Orchestrator confirms before using it (not applied)")
        _log(tid, rec)
        return MEDIUM
    if apply:
        status = gate.ledger_rows().get(tid, {}).get("Status")
        if status not in (None, "", "ready", "blocked"):
            _log(tid, rec)
            raise NoDecision(f"{tid} is '{status}': --apply changes only a task that has not started")
        set_header(t["file"], selected["tool"], sel_model, sel_effort,
                   (backup["tool"], backup["model"], backup["effort"]) if backup else None)
        if status:
            subprocess.run([sys.executable, str(FLOW_ROOT / "tools" / "ledger.py"), "set", tid,
                            "--tool", selected["tool"]], check=True, capture_output=True)
        rec["applied"] = True
        print(f"  applied to {Path(t['file']).name}")
    _log(tid, rec)
    return OK


def confirm(tid):
    """Apply the latest persisted assessment when - and only when - it is a medium-band record bound to
    the current Task File. This is the explicit confirmation the medium band asks for: it confirms THIS
    assessment of THIS contract (requirementsHash must still match, the record must be usable evidence),
    writes the Task File header like --apply, and logs a 'confirmation' event."""
    t = gate.parse(tid)
    text = Path(t["file"]).read_text(encoding="utf-8-sig")
    req = gate.requirements_hash(text)
    try:
        rec = latest_assessment(tid)
    except ValueError as e:
        print(f"{tid}: the routing record is unreadable: {e}")
        return NO_DECISION
    problems = _evidence_problems(rec, req)
    if problems:
        for p in problems:
            print(f"{tid}: {p}")
        return NO_DECISION
    if rec.get("band") != "medium":
        print(f"{tid}: the recorded assessment is band '{rec.get('band')}': --confirm applies only a "
              "medium-band assessment (a high band applies with --apply, a low band is no evidence)")
        return NO_DECISION
    sel = rec.get("selected") or {}
    if not sel.get("tool"):
        print(f"{tid}: the recorded assessment selected no option")
        return NO_DECISION
    status = gate.ledger_rows().get(tid, {}).get("Status")
    if status not in (None, "", "ready", "blocked"):
        print(f"{tid} is '{status}': confirmation changes only a task that has not started")
        return NO_DECISION
    backup = rec.get("backup") or {}
    set_header(t["file"], sel["tool"], sel.get("model"), sel.get("effort"),
               (backup.get("tool"), backup.get("model"), backup.get("effort")) if backup else None)
    if status:
        subprocess.run([sys.executable, str(FLOW_ROOT / "tools" / "ledger.py"), "set", tid,
                        "--tool", sel["tool"]], check=True, capture_output=True)
    _log(tid, {"event": "confirmation", "task": tid, "at": now_iso(), "requirementsHash": req,
               "band": "medium", "assessment": rec.get("at"),
               "jevRequestId": rec.get("requestId") or (rec.get("jev") or {}).get("requestId"),
               "confirmed": {"option": sel.get("option"), "tool": sel.get("tool"),
                             "model": sel.get("model"), "effort": sel.get("effort")}})
    print(f"{tid}: confirmed the medium-band assessment of {rec.get('at')} "
          f"(Tool: {sel.get('tool')}, Model: {sel.get('model')})")
    return OK


# --- persisted records and launch admission ------------------------------------------------------------------------
def _rt_dir(rt_dir=None):
    """The record folder, resolved per call: a patched or relocated FLOW_ROOT must redirect it."""
    return Path(rt_dir) if rt_dir else FLOW_ROOT / "tasks" / ".runtime"


def _log(tid, rec, rt_dir=None):
    rt = _rt_dir(rt_dir)
    rt.mkdir(parents=True, exist_ok=True)
    p = rt / f"{tid}.route.json"
    hist = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
    tmp = p.with_suffix(p.suffix + ".tmp")  # temp + replace: never a half-written record (protocol: Runtime state)
    try:
        tmp.write_text(json.dumps(hist + [rec], indent=2, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, p)
    finally:
        tmp.unlink(missing_ok=True)


def history(tid, rt_dir=None):
    """The persisted routing history of one task. Malformed content raises ValueError - a record that
    cannot be read admits nothing."""
    p = _rt_dir(rt_dir) / f"{tid}.route.json"
    if not p.exists():
        return []
    data = json.loads(p.read_text(encoding="utf-8-sig"))
    if not isinstance(data, list) or any(not isinstance(e, dict) for e in data):
        raise ValueError(f"{p.name}: expected a list of records")
    for e in data:
        if e.get("task") not in (None, tid):
            raise ValueError(f"{p.name}: a record belongs to {e.get('task')}")
    return data


def latest_assessment(tid, rt_dir=None):
    """The newest persisted assessment (schemaVersion 1), or None."""
    for e in reversed(history(tid, rt_dir)):
        if e.get("event") == "assessment" and e.get("schemaVersion") == 1:
            return e
    return None


def _config_kv(a, nxt):
    """The `key=value` a Codex `-c`/`--config` token carries (the `--config=k=v` spelling too), else None."""
    if a in ("-c", "--config"):
        return nxt if "=" in nxt else None
    m = re.match(r"^(?:-c|--config)=(.+)$", a)
    return m.group(1) if m and "=" in m.group(1) else None


def _config_value(v):
    """A `-c k=v` value parses as TOML: one pair of matching quotes is syntax, not part of the string."""
    return v[1:-1] if len(v) > 1 and v[0] == v[-1] and v[0] in "\"'" else v


def env_selected(tool):
    """(model, effort) AGENTFLOW_<TOOL>_ARGS would set when the Task File names none - the same tokens
    run_task.remove_overridden guards, duplicated here because this standalone tool cannot import the
    launcher. The `-c`/`--config` k=v spellings are Codex flags: another tool's args keep them as
    ordinary tokens. Codex layers its overrides in order, so a repeated key resolves to the LAST
    occurrence, and its dedicated flag layer (-m/--model, --effort) outranks the -c keys."""
    args = [a for a in os.environ.get(f"AGENTFLOW_{tool.upper()}_ARGS", "").split() if a]
    model = effort = cfg_model = cfg_effort = None
    for i, a in enumerate(args):
        nxt = args[i + 1] if i + 1 < len(args) else ""
        if model is None and a in ("-m", "--model") and nxt:
            model = nxt
        elif model is None and (m := re.match(r"^(?:-m|--model)=(.+)$", a)):
            model = m.group(1)
        elif effort is None and a == "--effort" and nxt:
            effort = nxt
        elif effort is None and a.startswith("--effort="):
            effort = a.split("=", 1)[1]
        elif tool == "codex" and (kv := _config_kv(a, nxt)) is not None:
            key, val = kv.split("=", 1)
            if key == "model":
                cfg_model = _config_value(val)
            elif key == "model_reasoning_effort":
                cfg_effort = _config_value(val)
    return model or cfg_model, effort or cfg_effort


def identity_tier(o, model, effort):
    """The effort tier a launch on this option actually reaches. model_by_effort names encode their tier;
    an efforts-style option runs at the effort flag (header line beats machine args); the rest sit at
    their declared 'tier' (or default_effort), else medium."""
    if model:
        for tier, m in (o.get("model_by_effort") or {}).items():
            if m == model:
                return tier
    return effort or o.get("default_effort") or o.get("tier") or "medium"


def identity_problems(required, tool, header_model, header_effort):
    """Why the launch the header+env actually resolve to cannot meet the recorded requirement."""
    required = required or {}
    env_model, env_effort = env_selected(tool)
    model, effort = header_model or env_model, header_effort or env_effort
    name, o = quota_groups.option_for(tool, model)
    if o is None:
        if model:
            return [f"{tool} model '{model}' is not in model-options.json: adequacy cannot be verified"]
        return [f"model-options.json describes no default model for {tool}: name one in the Task File's "
                "Model: line or in the configuration"]
    tier = identity_tier(o, model, effort)
    problems = []
    need = required.get("effort")
    if need and need in EFFORT_ORDER:
        if tier not in EFFORT_ORDER:
            problems.append(f"{tool} would run '{model or 'the default model'}' at an unverifiable effort "
                            f"('{tier}'): the recorded requirement is >= {need}")
        elif EFFORT_ORDER.index(tier) < EFFORT_ORDER.index(need):
            problems.append(f"{tool} would run '{model or 'the default model'}' at effort {tier}: below the "
                            f"recorded requirement >= {need}")
    cap, cx = o.get("max_complexity"), required.get("complexity")
    if cap is not None and cx is not None and float(cx) > float(cap) + 0.5:
        problems.append(f"{name} caps at complexity {cap}; the task was assessed {cx:.2f}")
    return problems


def _evidence_problems(rec, req_hash):
    """Why the latest persisted assessment cannot bind a launch: missing, stale (checked only
    when req_hash is given), non-ok, low-confidence, malformed (no usable requirement), or without
    TypeSafe provenance. [] means the record is usable evidence; every problem is diagnosable."""
    if rec is None:
        return ["no recorded routing assessment: run route.py on the task"]
    if req_hash is not None and rec.get("requirementsHash") != req_hash:
        return ["the recorded assessment is stale: the task contract changed "
                "(requirementsHash differs); route the task again"]
    if rec.get("status") != "ok":
        detail = rec.get("blocked") or rec.get("error") or ""
        return [f"the recorded assessment is '{rec.get('status')}'"
                + (f": {detail}" if detail else "")]
    if rec.get("band") == "low":
        return ["the recorded assessment is 'low-confidence': clarify the task or fix tool "
                "access, then route it again"]
    required = rec.get("required")
    if not isinstance(required, dict) or not (required.get("effort")
                                              or required.get("complexity") is not None):
        return ["the recorded assessment is malformed: it carries no usable requirement; "
                "route the task again"]
    if not ((rec.get("jev") or {}).get("requestId") or rec.get("requestId")):
        return ["the recorded assessment names no TypeSafe request: provenance is required; "
                "route the task again"]
    return []


def assessment_problems(t, rt_dir=None):
    """(problems, evidence): whether the task carries usable Jev evidence - the record-level gate
    tick.py runs without resolving the launch's env overrides. A `Routing exception:` header line
    is an explanatory note recorded with the admission; it never substitutes for evidence."""
    try:
        text = Path(t["file"]).read_text(encoding="utf-8-sig")
        req_hash = gate.requirements_hash(text)
    except (KeyError, TypeError, OSError) as e:
        return [f"the Task File cannot be read for admission: {e}"], None
    exception = gate.field(gate.header(text), "Routing exception")
    try:
        rec = latest_assessment(t["id"], rt_dir)
    except ValueError as e:
        rec, problems = None, [f"the routing record is unreadable: {e}"]
    else:
        problems = _evidence_problems(rec, req_hash)
    if problems:
        if exception:
            problems = problems + ["the 'Routing exception' line is an explanatory note only; "
                                   "it does not replace the assessment"]
        return problems, None
    evidence = {"source": "jev", "requirementsHash": req_hash, "assessedAt": rec.get("at"),
                "jevRequestId": (rec.get("jev") or {}).get("requestId") or rec.get("requestId"),
                "band": rec.get("band"),
                "required": rec.get("required"), "floor": rec.get("floor"),
                "selected": rec.get("selected")}
    if exception:
        evidence["exception"] = exception
    return [], evidence


def admission(t, tool, rt_dir=None):
    """(problems, evidence): the launch-side gate. assessment_problems plus the resolved-identity check:
    after env/CLI overrides the selected model/effort must still meet the recorded requirement."""
    problems, evidence = assessment_problems(t, rt_dir)
    if problems or not evidence or evidence["source"] != "jev":
        return problems, evidence
    if tool and tool in CLI_TOOLS:
        problems = identity_problems(evidence.get("required"), tool, t.get("model"), t.get("effort"))
        if problems:
            return problems, None
        env_model, env_effort = env_selected(tool)
        model, effort = t.get("model") or env_model, t.get("effort") or env_effort
        _name, o = quota_groups.option_for(tool, model)
        # launch-time recheck of the contract restrictions, not only the recorded numbers: the
        # option the resolved identity names must still pass role, availability windows and
        # tester independence on the day of the launch.
        if o is not None and t.get("role"):
            avoid = None
            if t.get("role") == "tester" and t.get("checked"):
                try:
                    checked_text = Path(t["checked"]["file"]).read_text(encoding="utf-8-sig")
                    checked_tool = gate.field(gate.header(checked_text), "Tool")
                    prefer = (_config().get("prefer") or [])
                except (OSError, NoDecision):
                    checked_tool, prefer = None, []
                avoid = checked_tool if checked_tool not in prefer else None
            reason = static_reason(o, t["role"], avoid, date.today().isoformat())
            if reason:
                return [f"the admitted option {_name} fails the launch-time recheck: {reason}"], None
        evidence = dict(evidence)
        evidence["admitted"] = {"tool": tool, "model": model, "effort": effort,
                                "tier": identity_tier(o, model, effort),
                                "option": _name}
        sel = evidence.get("selected") or {}
        evidence["deviation"] = bool(sel) and (sel.get("tool"), sel.get("model"), sel.get("effort")) != \
            (tool, model, effort)
    # The project admission policy is the same at every entry: a deactivated platform/model or
    # a backend outside the supported set is refused here exactly as routing selection, the
    # Jev backup and Studio chat refuse it - including a --manual launch's header identity.
    adm_tool = tool if tool in CLI_TOOLS else str(t.get("tool") or "")
    adm_model = model if tool in CLI_TOOLS else str(t.get("model") or "")
    if adm_tool and not adm_model:
        # an empty Model line runs the CLI's own default: the policy binds the
        # resolved identity, not only the platform; a managed CLI whose true
        # default the catalogue cannot declare is refused before a worker runs
        # it unattended - a --manual attempt is the human's own session and
        # gets a visible warning instead of a silent pass
        adm_model = cli_default_model(adm_tool)
        if not adm_model:
            why = (f"the catalogue declares no default model for '{adm_tool}': "
                   "an empty Model line cannot bind the model the session runs")
            if tool in CLI_TOOLS:
                return [f"{why} - name the model in the Task File"], None
            print(f"warning: {why} - the model this session runs is unchecked",
                  file=sys.stderr)
            evidence = dict(evidence)
            evidence["warning"] = why
    if adm_tool:
        admissible, why = project_model_admission(project_state(), adm_tool, adm_model)
        if not admissible:
            return [f"the project admission policy refuses this launch: {why}"], None
    return [], evidence


def log_admission(tid, evidence, rt_dir=None):
    """Record one admitted launch as an 'admission' event bound to the Jev evidence. A present
    `Routing exception:` header note rides along as metadata, never as the admission's source;
    historical 'human-exception' events stay in existing records as audit data."""
    ev = {"event": "admission", "task": tid, "at": now_iso(),
          "requirementsHash": evidence.get("requirementsHash"),
          "source": evidence.get("source", "jev"), "admitted": evidence.get("admitted"),
          "deviation": evidence.get("deviation"), "jevRequestId": evidence.get("jevRequestId")}
    if evidence.get("exception"):
        ev["routingException"] = evidence["exception"]
    if evidence.get("warning"):
        ev["warning"] = evidence["warning"]
    _log(tid, ev, rt_dir)


def backup_ok(tid, tool, model, effort, rt_dir=None, t=None):
    """(ok, reason): may the recorded backup serve this task? Same evidence rule as the primary
    launch: a usable requirements-bound assessment (stale when `t` is given), an adequate identity,
    and the live machine-registry hold on the backup's quota group consulted at call time."""
    try:
        rec = latest_assessment(tid, rt_dir)
    except ValueError as e:
        return False, f"the routing record is unreadable: {e}"
    req_hash = None
    if t is not None:
        try:
            req_hash = gate.requirements_hash(Path(t["file"]).read_text(encoding="utf-8-sig"))
        except (KeyError, TypeError, OSError) as e:
            return False, f"the Task File cannot be read for admission: {e}"
    problems = _evidence_problems(rec, req_hash)
    if problems:
        return False, "; ".join(problems)
    problems = identity_problems(rec.get("required"), tool, model, effort)
    if problems:
        return False, "; ".join(problems)
    env_model, _env_effort = env_selected(tool)
    name, o = quota_groups.option_for(tool, model or env_model)
    admissible, why = project_model_admission(project_state(), tool, model or env_model)
    if not admissible:
        return False, f"the project admission policy refuses the backup: {why}"
    end = machine_capacity.limit_until(tool, (o or {}).get("quota_group"))
    if end:
        return False, f"{name or tool} is limited until {end.strftime('%Y-%m-%dT%H:%M:%SZ')}"
    return True, ""


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("id")
    ap.add_argument("--apply", action="store_true", help="write the selection into the Task File (high band only)")
    ap.add_argument("--confirm", action="store_true",
                    help="apply the persisted medium-band assessment (explicit confirmation of this contract)")
    a = ap.parse_args()
    try:
        sys.exit(confirm(a.id) if a.confirm else route(a.id, a.apply))
    except (NoDecision, gate.TaskError) as e:
        print(f"{a.id}: no recommendation: {e}. Decide by {FLOW_ROOT.name}/roles/tool-routing.md")
        sys.exit(NO_DECISION)


if __name__ == "__main__":
    main()
