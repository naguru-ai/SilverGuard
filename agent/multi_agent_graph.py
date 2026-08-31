import sqlite3
from typing import Any, Dict

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt

from agent.state import SilverGuardAgentState
from agent.followup_questions import (
    build_missing_information_question,
)
from agent.memory_service import (
    save_confirmed_profile,
    search_user_memory,
)
from agent.assessment_explanation import (
    generate_assessment_explanation,
)
from agent.trace_service import write_assessment_trace

from agents.intake_agent import intake_agent
from agents.assessment_agent import assessment_agent
from agents.review_agent import review_agent


def append_agent_path(state, agent_name):
    return (
        state.get("agent_path", [])
        + [agent_name]
    )


def load_memory_node(
    state: SilverGuardAgentState,
) -> Dict[str, Any]:

    user_id = state.get("user_id")

    if not user_id:
        return {"memory_context": []}

    try:
        memories = search_user_memory(
            user_id=user_id,
            query=(
                "Relevant prior SilverGuard "
                "case context."
            ),
        )

        return {
            "memory_context":
                memories.get("results", [])
        }

    except Exception:
        return {"memory_context": []}


def intake_agent_node(
    state: SilverGuardAgentState,
) -> Dict[str, Any]:

    result = intake_agent.run(state)

    return {
        **result,
        "agent_path": append_agent_path(
            state,
            intake_agent.name,
        ),
    }


def route_intake(state):
    return state["next_action"]


def ask_missing_node(state):
    return {
        "assistant_response":
            build_missing_information_question(
                state
            )
    }


def profile_error_node(state):
    return {
        "assistant_response": (
            "I found a problem with the "
            "information provided: "
            + " ".join(
                state.get("profile_errors", [])
            )
        )
    }


def confirm_profile_node(state):

    profile = {
        "state": state.get("state"),
        "age": state.get("age"),
        "monthly_income":
            state.get("monthly_income"),
        "countable_resources":
            state.get("countable_resources"),
        "care_type":
            state.get("care_type"),
        "texas_resident":
            state.get("texas_resident"),
    }

    response = interrupt(
        {
            "type": "profile_confirmation",
            "message":
                "Please confirm that this profile is correct.",
            "profile": profile,
            "actions": ["confirm", "edit"],
        }
    )

    if response == "confirm":

        user_id = state.get("user_id")

        if user_id:
            save_confirmed_profile(
                user_id=user_id,
                profile=profile,
            )

        return {
            "profile_confirmed": True,
            "next_action":
                "continue_assessment",
            "assistant_response":
                "Profile confirmed.",
        }

    return {
        "profile_confirmed": False,
        "next_action": "edit_profile",
        "assistant_response": (
            "Please tell me what "
            "information you want to change."
        ),
    }


def route_confirmation(state):
    if state.get("profile_confirmed"):
        return "continue_assessment"

    return "edit_profile"


def assessment_agent_node(state):

    result = assessment_agent.run(state)

    return {
        **result,
        "agent_path": append_agent_path(
            state,
            assessment_agent.name,
        ),
    }


def route_assessment(state):

    if state.get("next_action") == \
            "human_handoff":
        return "human_handoff"

    return "explain"


def explain_node(state):

    explanation = (
        generate_assessment_explanation(
            assessment_status=
                state["assessment_status"],
            requirements=
                state["requirements_result"],
            next_steps=
                state.get("next_steps", []),
        )
    )

    return {
        "assessment_summary": explanation,
    }


def review_agent_node(state):

    result = review_agent.run(state)

    return {
        **result,
        "agent_path": append_agent_path(
            state,
            review_agent.name,
        ),
    }


def route_review(state):
    return state["review_status"]


def approved_node(state):

    update = {
        "assistant_response":
            state["assessment_summary"]
    }

    trace_state = dict(state)
    trace_state.update(update)

    write_assessment_trace(
        trace_state,
        outcome_type=
            "multi_agent_assessment_completed",
    )

    return update


def human_handoff_node(state):

    update = {
        "needs_human_review": True,
        "assistant_response": (
            "SilverGuard could not safely "
            "complete this assessment without "
            "additional human review."
        ),
    }

    trace_state = dict(state)
    trace_state.update(update)

    write_assessment_trace(
        trace_state,
        outcome_type=
            "multi_agent_safe_handoff",
    )

    return update


builder = StateGraph(
    SilverGuardAgentState
)

builder.add_node(
    "load_memory",
    load_memory_node,
)

builder.add_node(
    "intake_agent",
    intake_agent_node,
)

builder.add_node(
    "ask_missing",
    ask_missing_node,
)

builder.add_node(
    "profile_error",
    profile_error_node,
)

builder.add_node(
    "confirm_profile",
    confirm_profile_node,
)

builder.add_node(
    "assessment_agent",
    assessment_agent_node,
)

builder.add_node(
    "explain",
    explain_node,
)

builder.add_node(
    "review_agent",
    review_agent_node,
)

builder.add_node(
    "approved",
    approved_node,
)

builder.add_node(
    "human_handoff",
    human_handoff_node,
)


builder.add_edge(
    START,
    "load_memory",
)

builder.add_edge(
    "load_memory",
    "intake_agent",
)

builder.add_conditional_edges(
    "intake_agent",
    route_intake,
    {
        "ask_missing_information":
            "ask_missing",
        "handle_profile_error":
            "profile_error",
        "confirm_profile":
            "confirm_profile",
    },
)

builder.add_edge(
    "ask_missing",
    END,
)

builder.add_edge(
    "profile_error",
    END,
)

builder.add_conditional_edges(
    "confirm_profile",
    route_confirmation,
    {
        "continue_assessment":
            "assessment_agent",
        "edit_profile":
            END,
    },
)

builder.add_conditional_edges(
    "assessment_agent",
    route_assessment,
    {
        "explain":
            "explain",
        "human_handoff":
            "human_handoff",
    },
)

builder.add_edge(
    "explain",
    "review_agent",
)

builder.add_conditional_edges(
    "review_agent",
    route_review,
    {
        "approved":
            "approved",
        "human_review_required":
            "human_handoff",
    },
)

builder.add_edge(
    "approved",
    END,
)

builder.add_edge(
    "human_handoff",
    END,
)


connection = sqlite3.connect(
    "silverguard_multi_agent.db",
    check_same_thread=False,
)

checkpointer = SqliteSaver(
    connection
)

multi_agent_graph = builder.compile(
    checkpointer=checkpointer
)
