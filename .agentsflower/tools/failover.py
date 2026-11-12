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

import limit_detection
import local_adapter
import machine_capacity
import quota_groups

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
) -> dict:
    """Determine the next best fallback tool and model given a failure."""
    # Find which tier the failed tool belongs to
    current_tier_num = 1
    found = False
    for t in FAILOVER_TIERS:
        for c in t["candidates"]:
            if c["tool"] == failed_tool and (not failed_model or c["model"] == failed_model):
                current_tier_num = t["tier"]
                found = True
                break
        if found:
            break

    # Look for candidates in subsequent tiers
    for t in FAILOVER_TIERS:
        if t["tier"] > current_tier_num:
            if t["type"] == "local_zero_cost":
                best_local = local_adapter.select_best_coding_model()
                if best_local:
                    return {
                        "tool": "local",
                        "model": best_local["id"],
                        "tier": t["tier"],
                        "runtime": best_local.get("runtime_id", "ollama"),
                        "type": "local_zero_cost",
                        "reason": f"Failover from {failed_tool} due to {failure_reason}",
                    }
            else:
                c = t["candidates"][0]
                return {
                    "tool": c["tool"],
                    "model": c["model"],
                    "tier": t["tier"],
                    "type": t["type"],
                    "reason": f"Failover from {failed_tool} due to {failure_reason}",
                }

    # If all cloud tiers exhausted, try local regardless of tier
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
    }


def transfer_session_context(
    messages: list[dict],
    from_tool: str,
    to_candidate: dict,
) -> list[dict]:
    """Inject failover continuity notice into conversation history."""
    notice = (
        f"[AgentsFlower Failover Protocol]: Cloud model '{from_tool}' reached quota or limit. "
        f"Session seamlessly migrated to Tier {to_candidate['tier']} ({to_candidate['tool']}: {to_candidate['model']}). "
        f"Full conversation and task contract preserved."
    )
    migrated = list(messages)
    migrated.append({"role": "system", "content": notice})
    return migrated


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
