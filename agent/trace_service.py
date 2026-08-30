import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4


TRACE_FILE = Path("traces/assessment_trace.jsonl")


def get_git_commit():
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            text=True,
        ).strip()
    except Exception:
        return None


def simplify_policy_evidence(matches):
    evidence = []

    for match in matches or []:
        metadata = match.get("metadata", {}) if isinstance(match, dict) else {}

        evidence.append({
            "id": match.get("id") if isinstance(match, dict) else None,
            "score": match.get("score") if isinstance(match, dict) else None,
            "topic": metadata.get("topic"),
            "source": metadata.get("source"),
            "source_url": metadata.get("source_url"),
        })

    return evidence


def write_assessment_trace(state, outcome_type="assessment"):
    TRACE_FILE.parent.mkdir(parents=True, exist_ok=True)

    trace = {
        "assessment_id": str(uuid4()),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "outcome_type": outcome_type,
        "user_id": state.get("user_id"),
        "git_commit": get_git_commit(),

        "models": {
            "generation": "Qwen/Qwen3-30B-A3B-Instruct-2507",
            "embedding": "Qwen/Qwen3-Embedding-8B",
        },

        "profile": {
            "state": state.get("state"),
            "age": state.get("age"),
            "monthly_income": state.get("monthly_income"),
            "countable_resources": state.get("countable_resources"),
            "care_type": state.get("care_type"),
            "disability_status": state.get("disability_status"),
            "texas_resident": state.get("texas_resident"),
            "profile_confirmed": state.get("profile_confirmed"),
        },

        "rules_executed": [
            {
                "rule_id": result.get("rule_id"),
                "rule_version": result.get("rule_version"),
                "status": result.get("status"),
                "profile_value": result.get("profile_value"),
                "rule_value": result.get("rule_value"),
            }
            for result in (state.get("requirements_result") or [])
        ],

        "policy_evidence": simplify_policy_evidence(
            state.get("retrieved_policy", [])
        ),

        "tool_error": state.get("tool_error"),
        "retry_count": state.get("retry_count", 0),
        "needs_human_review": state.get("needs_human_review", False),
        "assessment_status": state.get("assessment_status"),
        "next_steps": state.get("next_steps", []),
    }

    with TRACE_FILE.open("a") as file:
        file.write(json.dumps(trace) + "\n")

    return trace
