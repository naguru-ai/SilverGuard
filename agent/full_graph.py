import sqlite3
from typing import Any, Dict

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt

from agent.state import SilverGuardAgentState
from agent.profile_intake import process_profile_message
from agent.profile_routing import decide_profile_next_action
from agent.followup_questions import build_missing_information_question
from agent.memory_service import (
    save_confirmed_profile,
    search_user_memory,
)
from agent.assessment_flow import (
    retrieve_assessment_policy,
    load_assessment_rules,
    run_assessment_checks,
)
from agent.assessment_aggregation import aggregate_assessment
from agent.assessment_explanation import generate_assessment_explanation
from agent.trace_service import write_assessment_trace


def load_memory_node(state: SilverGuardAgentState) -> Dict[str, Any]:
    user_id = state.get("user_id")

    if not user_id:
        return {"memory_context": []}

    try:
        memories = search_user_memory(
            user_id=user_id,
            query="Relevant prior SilverGuard case context.",
        )

        return {
            "memory_context": memories.get("results", [])
        }

    except Exception:
        return {
            "memory_context": []
        }


def process_profile_node(state: SilverGuardAgentState) -> Dict[str, Any]:
    return process_profile_message(state)


def decide_profile_node(state: SilverGuardAgentState) -> Dict[str, Any]:
    return decide_profile_next_action(state)


def ask_missing_information_node(
    state: SilverGuardAgentState,
) -> Dict[str, Any]:
    return {
        "assistant_response": build_missing_information_question(state)
    }


def handle_profile_error_node(
    state: SilverGuardAgentState,
) -> Dict[str, Any]:
    errors = state.get("profile_errors", [])

    return {
        "assistant_response": (
            "I found a problem with the information provided: "
            + " ".join(errors)
        )
    }


def confirm_profile_node(
    state: SilverGuardAgentState,
) -> Dict[str, Any]:
    profile_summary = {
        "state": state.get("state"),
        "age": state.get("age"),
        "monthly_income": state.get("monthly_income"),
        "countable_resources": state.get("countable_resources"),
        "care_type": state.get("care_type"),
        "texas_resident": state.get("texas_resident"),
    }

    response = interrupt(
        {
            "type": "profile_confirmation",
            "message": "Please confirm that this profile is correct.",
            "profile": profile_summary,
            "actions": ["confirm", "edit"],
        }
    )

    if response == "confirm":
        user_id = state.get("user_id")

        if user_id:
            save_confirmed_profile(
                user_id=user_id,
                profile=profile_summary,
            )

        return {
            "profile_confirmed": True,
            "next_action": "continue_assessment",
            "assistant_response": "Profile confirmed.",
        }

    return {
        "profile_confirmed": False,
        "next_action": "edit_profile",
        "assistant_response": (
            "Please tell me what information you want to change."
        ),
    }


def retrieve_policy_node(
    state: SilverGuardAgentState,
) -> Dict[str, Any]:
    """
    Retrieve policy evidence with one retry.
    """

    last_error = None

    for attempt in range(2):
        try:
            result = retrieve_assessment_policy(state)

            return {
                **result,
                "tool_error": None,
                "retry_count": attempt,
            }

        except Exception as exc:
            last_error = str(exc)

    return {
        "retrieved_policy": [],
        "policy_supported": False,
        "tool_error": last_error,
        "retry_count": 1,
    }


def route_policy_support(
    state: SilverGuardAgentState,
) -> str:
    if state.get("policy_supported"):
        return "supported"

    return "unsupported"


def unsupported_policy_node(
    state: SilverGuardAgentState,
) -> Dict[str, Any]:

    if state.get("tool_error"):
        message = (
            "I could not access the required Texas HHSC policy "
            "evidence after retrying. I will not complete the "
            "assessment without authoritative evidence. "
            "Human review is required."
        )
    else:
        message = (
            "I could not retrieve enough authoritative Texas HHSC "
            "policy evidence to complete this assessment safely. "
            "Human review is required."
        )

    update = {
        "needs_human_review": True,
        "assessment_status": "human_review_required",
        "assistant_response": message,
    }

    trace_state = dict(state)
    trace_state.update(update)

    write_assessment_trace(
        trace_state,
        outcome_type="safe_handoff",
    )

    return update


def load_rules_node(
    state: SilverGuardAgentState,
) -> Dict[str, Any]:
    return load_assessment_rules(state)


def run_checks_node(
    state: SilverGuardAgentState,
) -> Dict[str, Any]:
    return run_assessment_checks(state)


def aggregate_node(
    state: SilverGuardAgentState,
) -> Dict[str, Any]:
    result = aggregate_assessment(
        state.get("requirements_result", [])
    )

    return result


def explain_node(
    state: SilverGuardAgentState,
) -> Dict[str, Any]:
    explanation = generate_assessment_explanation(
        assessment_status=state["assessment_status"],
        requirements=state["requirements_result"],
        next_steps=state.get("next_steps", []),
    )

    update = {
        "assessment_summary": explanation,
        "assistant_response": explanation,
    }

    trace_state = dict(state)
    trace_state.update(update)

    write_assessment_trace(
        trace_state,
        outcome_type="assessment_completed",
    )

    return update


def route_profile(state: SilverGuardAgentState) -> str:
    return state["next_action"]


builder = StateGraph(SilverGuardAgentState)

builder.add_node("load_memory", load_memory_node)
builder.add_node("process_profile", process_profile_node)
builder.add_node("decide_profile", decide_profile_node)
builder.add_node("ask_missing_information", ask_missing_information_node)
builder.add_node("handle_profile_error", handle_profile_error_node)
builder.add_node("confirm_profile", confirm_profile_node)

builder.add_node("retrieve_policy", retrieve_policy_node)
builder.add_node("unsupported_policy", unsupported_policy_node)
builder.add_node("load_rules", load_rules_node)
builder.add_node("run_checks", run_checks_node)
builder.add_node("aggregate", aggregate_node)
builder.add_node("explain", explain_node)

builder.add_edge(START, "load_memory")
builder.add_edge("load_memory", "process_profile")
builder.add_edge("process_profile", "decide_profile")

builder.add_conditional_edges(
    "decide_profile",
    route_profile,
    {
        "ask_missing_information": "ask_missing_information",
        "handle_profile_error": "handle_profile_error",
        "confirm_profile": "confirm_profile",
    },
)

builder.add_edge("ask_missing_information", END)
builder.add_edge("handle_profile_error", END)

def route_after_confirmation(
    state: SilverGuardAgentState,
) -> str:
    if state.get("profile_confirmed"):
        return "continue_assessment"

    return "edit_profile"


builder.add_conditional_edges(
    "confirm_profile",
    route_after_confirmation,
    {
        "continue_assessment": "retrieve_policy",
        "edit_profile": END,
    },
)

builder.add_conditional_edges(
    "retrieve_policy",
    route_policy_support,
    {
        "supported": "load_rules",
        "unsupported": "unsupported_policy",
    },
)

builder.add_edge("unsupported_policy", END)
builder.add_edge("load_rules", "run_checks")
builder.add_edge("run_checks", "aggregate")
builder.add_edge("aggregate", "explain")
builder.add_edge("explain", END)

connection = sqlite3.connect(
    "silverguard_full_checkpoints.db",
    check_same_thread=False,
)

checkpointer = SqliteSaver(connection)

silverguard_graph = builder.compile(
    checkpointer=checkpointer
)
