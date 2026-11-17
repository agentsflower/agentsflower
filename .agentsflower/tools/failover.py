#!/usr/bin/env python3
"""AgentsFlower Adaptive Model Failover Router.

Provides automated, context-preserving failover when CLI or API models hit
token budgets, rate limits (429), or quota exhaustion:
- Tier 1: High-Confidence Cloud (Devin swe-2-high, Claude 3.7 Sonnet)
- Tier 2: Secondary Cloud (Codex GPT-6.1, Gemini 3.8 Flash, Kimi K3)
- Tier 3: Zero-Cost Local Runtimes (Ollama DeepSeek-R1 / Qwen 2.5 Coder, LM Studio)
"""
import argparse
import glob
import json
import os
import shutil
import sys
from datetime import date
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_DIR))
try:
    from paths import FLOW_ROOT, REPO_ROOT
except ImportError:
    FLOW_ROOT = TOOLS_DIR.parent
    REPO_ROOT = FLOW_ROOT.parent

import local_adapter
import machine_capacity
import quota_groups
import route

# Compatibility shim for get_failover_status()/the `status` display only - NOT a
# selection source: resolve_failover_candidate draws candidates from
# route.shared_failover_candidates (T-354), the one source failover shares with
# routing, so locally-unsupported and held options are ruled out there.
FAILOVER_TIERS = [
    {
        "tier": 1,
        "name": "High-Confidence Cloud Tier",
        "primary_tool": "devin",
        "default_model": "swe-2-high",
        "candidates": [
            {"tool": "devin", "model": "swe-2-high", "label": "Devin AI swe-2"},
            {"tool": "claude", "model": "claude-3-7-sonnet", "label": "Claude 3.7 Sonnet"},
        ],
        "type": "cloud",
    },
    {
        "tier": 2,
        "name": "Secondary Cloud Tier",
        "primary_tool": "codex",
        "default_model": "gpt-6.1-sol",
        "candidates": [
            {"tool": "codex", "model": "gpt-6.1-sol", "label": "Codex / GPT-6.1"},
            {"tool": "devin", "model": "gemini-3.8-flash", "label": "Devin Gemini 3.8 Flash"},
            {"tool": "devin", "model": "kimi-k3", "label": "Devin Kimi K3"},
        ],
        "type": "cloud",
    },
    {
        "tier": 3,
        "name": "Zero-Cost Local Runtime Tier",
        "primary_tool": "local",
        "default_model": "auto",
        "candidates": [
            {"tool": "local", "model": "deepseek-r1", "label": "Ollama DeepSeek-R1"},
            {"tool": "local", "model": "qwen2.5-coder", "label": "Ollama Qwen 2.5 Coder"},
            {"tool": "local", "model": "lmstudio", "label": "LM Studio Local Server"},
        ],
        "type": "local_zero_cost",
    },
]


def _cli_present(tool: str) -> bool:
    """A runnable CLI exists for <tool>: the AGENTFLOW_<TOOL> path override when set,
    else a PATH lookup - the same admission evidence route.cli_usable uses."""
    configured = os.environ.get(f"AGENTFLOW_{tool.upper()}", "").strip()
    if configured:
        if "*" in configured:
            return bool(glob.glob(configured))
        return Path(configured).is_file() or shutil.which(configured) is not None
    return shutil.which(tool) is not None


def _cloud_candidate_state(candidate: dict, opts: dict, today: str) -> tuple[str, str]:
    """(state, detail) for a cloud reserve candidate, without a live provider probe:
    'held' - an observed quota/account hold is in force; 'missing' - the option is
    outside its declared window or the tool has no executable; 'unknown' - nothing
    rules it out and nothing was checked."""
    tool = candidate["tool"]
    _name, opt = quota_groups.option_for(tool, candidate.get("model"), opts)
    if opt:
        if opt.get("from", "0000") > today:
            return "missing", f"available from {opt['from']}"
        if opt.get("until", "9999") < today:
            return "missing", f"unavailable since {opt['until']}"
    try:
        end = machine_capacity.limit_until(tool, (opt or {}).get("quota_group"))
    except Exception as e:
        end, hold_error = None, e
    else:
        hold_error = None
    if end:
        return "held", f"limited until {end.strftime('%Y-%m-%dT%H:%M:%SZ')}"
    if not _cli_present(tool):
        return "missing", f"no {tool} executable"
    if hold_error is not None:
        return "unknown", f"hold state unreadable: {hold_error}"
    return "unknown", "no live check performed"


def get_failover_status() -> dict:
    """Return full failover hierarchy, active tier, and live local status."""
    local_probe = local_adapter.probe_all_runtimes(timeout=0.6)
    models = [dict(m, runtime_id=r["id"], base_url=r["base_url"], runtime_type=r["type"])
              for r in local_probe if r["online"] for m in r["models"]]
    best_local = local_adapter.select_best_coding_model(models)
    has_local = bool(best_local is not None)

    opts = quota_groups.options()
    today = date.today().isoformat()

    tiers = []
    for t in FAILOVER_TIERS:
        t_copy = dict(t)
        if t["type"] == "local_zero_cost":
            t_copy["online"] = has_local
            t_copy["basis"] = "probe"
            t_copy["best_model"] = best_local["id"] if best_local else "None online"
            t_copy["runtimes"] = local_probe
        else:
            candidates = []
            for c in t["candidates"]:
                state, detail = _cloud_candidate_state(c, opts, today)
                candidates.append({**c, "state": state, "detail": detail})
            t_copy["candidates"] = candidates
            if all(c["state"] in ("held", "missing") for c in candidates):
                t_copy["online"] = False
                t_copy["basis"] = "all candidates held or missing"
            else:
                t_copy["online"] = "unknown"
                t_copy["basis"] = "no live check performed"
        tiers.append(t_copy)

    return {
        "policy": "Tiered Context-Preserving Autonomous Failover",
        "active_tier": 1,
        "tiers": tiers,
        "local_available": has_local,
        "best_local_model": best_local,
    }


def resolve_failover_candidate(
    failed_tool: str,
    failed_model: str = "",
    failure_reason: str = "token_exhaustion",
    cfg: dict = None,
    role: str = "developer",
) -> dict:
    """Determine the next best fallback tool and model given a failure.

    Candidates come from route.shared_failover_candidates - the single
    candidate-selection result failover shares with routing - so a
    locally-unsupported backend (state 'missing') or a held quota group
    (state 'held') is never returned, and a failed <tool, model> pair is
    never re-offered. When nothing usable remains, local zero-cost is the
    emergency fallback and the 'wait' result reports each candidate's
    state/reason exactly as routing computes it. 'tier' in a cloud result
    is the resolved effort tier; local keeps the historic numeric 3."""
    if cfg is None:
        try:
            cfg = route._config()
        except route.NoDecision:
            cfg = {}
    try:
        shared = route.shared_failover_candidates(cfg, role=role)
    except Exception as e:
        shared = {"required": {}, "candidates": [], "excluded": {}, "error": str(e)}

    def _is_failed(c):
        return c["tool"] == failed_tool and (not failed_model or c["model"] == failed_model)

    for c in shared["candidates"]:
        if _is_failed(c) or not c["usable_locally"]:
            continue
        return {
            "tool": c["tool"],
            "model": c["model"],
            "tier": c["resolved_tier"],
            "option": c["option"],
            "effort": c["effort"],
            "type": "cloud",
            "reason": f"Failover from {failed_tool} due to {failure_reason}",
        }

    # If all cloud candidates are failed, held or missing, try local
    best_local = local_adapter.select_best_coding_model()
    if best_local:
        return {
            "tool": "local",
            "model": best_local["id"],
            "tier": 3,
            "runtime": best_local.get("runtime_id", "ollama"),
            "type": "local_zero_cost",
            "reason": "Emergency fallback to local zero-cost model",
        }

    return {
        "tool": "wait",
        "model": "none",
        "tier": 0,
        "type": "blocked",
        "reason": "All cloud quotas exhausted and no local model runtime online",
        "candidates": [{**{k: c.get(k) for k in
                           ("option", "tool", "model", "state", "reason", "held_until")},
                        **({"failed": True} if _is_failed(c) else {})}
                       for c in shared["candidates"]],
        "excluded": shared.get("excluded", {}),
    }


def is_candidate_switch(from_candidate: dict, to_candidate: dict) -> bool:
    """Whether from -> to is a real supported transition to a DIFFERENT candidate:
    the recorded executor changed - another tool, or the human's own 'manual'
    session. A retry on the same tool is no switch, and an end without a recorded
    executor proves nothing, so neither produces a switch message."""
    a, b = (from_candidate or {}).get("tool"), (to_candidate or {}).get("tool")
    return bool(a and b) and a != b


def failover_notice(from_candidate: dict, to_candidate: dict, saved: str = "") -> str:
    """The failover/switch notice line for a real supported transition to a different
    candidate, or an empty string when the candidates are not provably different.
    `saved` is the context the previous attempt actually left; the notice carries it
    verbatim and never claims a seamless migration or preservation that did not happen."""
    if not is_candidate_switch(from_candidate, to_candidate):
        return ""
    def _label(c):
        return f"{c.get('tool')}/{c['model']}" if c.get("model") else str(c.get("tool"))
    notice = (f"[AgentsFlower Failover Protocol]: a real candidate switch occurred - "
              f"{_label(from_candidate)} handed the task to {_label(to_candidate)}.")
    if saved:
        notice += f" Saved context from the previous attempt: {saved}"
    return notice


def transfer_session_context(
    messages: list[dict],
    from_tool: str,
    to_candidate: dict,
    saved: str = "",
) -> list[dict]:
    """Inject the failover continuity notice into conversation history - only for a real
    supported transition to a different candidate: a call that cannot prove one returns the
    history unchanged instead of appending a canned migration claim. `from_tool` is all that
    is known about the previous candidate, so a same-tool call never proves a switch."""
    notice = failover_notice({"tool": from_tool}, to_candidate, saved)
    if not notice:
        return list(messages)
    return [*messages, {"role": "system", "content": notice}]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="AgentsFlower Failover Router.")
    sub = ap.add_subparsers(dest="command")

    # status
    p_status = sub.add_parser("status", help="Print failover hierarchy and local runtime status")
    p_status.add_argument("--json", action="store_true", help="Output JSON format")

    # resolve
    p_res = sub.add_parser("resolve", help="Resolve fallback target for a limited tool")
    p_res.add_argument("--tool", required=True, help="Failed tool name (devin, claude, codex, etc.)")
    p_res.add_argument("--reason", default="token_limit", help="Reason for failure")

    args = ap.parse_args(argv)

    if args.command == "status" or not args.command:
        status = get_failover_status()
        if getattr(args, "json", False):
            print(json.dumps(status, indent=2))
            return 0

        print("\n=======================================================")
        print("  [AgentsFlower] Adaptive Model Failover Architecture")
        print("=======================================================")
        print(f"  Policy: {status['policy']}")
        print(f"  Local Runtimes Available: {'YES' if status['local_available'] else 'NO'}\n")
        for t in status["tiers"]:
            print(f"  Tier {t['tier']}: {t['name']}")
            print(f"    Type: {t['type']} | Online: {t['online']}")
            for c in t["candidates"]:
                state = f" [{c['state']}]" if c.get("state") else ""
                detail = f" - {c['detail']}" if c.get("detail") else ""
                print(f"      - {c['label']} ({c['tool']}:{c['model']}){state}{detail}")
        print("=======================================================\n")
        return 0

    if args.command == "resolve":
        target = resolve_failover_candidate(args.tool, failure_reason=args.reason)
        print(json.dumps(target, indent=2))
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
