import sqlite3
from typing import Dict, Any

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


def load_memory_node(state: SilverGuardAgentState) -> Dict[str, Any]:
    user_id = state.get("user_id")

    if not user_id:
        return {"memory_context": []}

    try:
        memories = search_user_memory(
            user_id=user_id,
            query=(
                "Relevant prior SilverGuard profile facts, "
                "care needs, and unresolved context."
            ),
        )

        return {
            "memory_context": memories.get("results", [])
        }

    except Exception:
        # Memory failure should not block intake.
        return {
            "memory_context": []
        }



def process_profile_node(state: SilverGuardAgentState) -> Dict[str, Any]:
    return process_profile_message(state)


def decide_next_action_node(state: SilverGuardAgentState) -> Dict[str, Any]:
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

    human_response = interrupt(
        {
            "type": "profile_confirmation",
            "message": "Please confirm that this profile is correct.",
            "profile": profile_summary,
            "actions": ["confirm", "edit"],
        }
    )

    if human_response == "confirm":
        user_id = state.get("user_id")

        if user_id:
            confirmed_profile = {
                "state": state.get("state"),
                "age": state.get("age"),
                "monthly_income": state.get("monthly_income"),
                "countable_resources": state.get("countable_resources"),
                "care_type": state.get("care_type"),
                "texas_resident": state.get("texas_resident"),
            }

            save_confirmed_profile(
                user_id=user_id,
                profile=confirmed_profile,
            )

        return {
            "profile_confirmed": True,
            "next_action": "profile_confirmed",
            "assistant_response": "Profile confirmed.",
        }

    return {
        "profile_confirmed": False,
        "next_action": "edit_profile",
        "assistant_response": (
            "Please tell me what information you want to change."
        ),
    }


def route_profile(state: SilverGuardAgentState) -> str:
    return state["next_action"]


builder = StateGraph(SilverGuardAgentState)

builder.add_node("load_memory", load_memory_node)
builder.add_node("process_profile", process_profile_node)
builder.add_node("decide_next_action", decide_next_action_node)
builder.add_node("ask_missing_information", ask_missing_information_node)
builder.add_node("handle_profile_error", handle_profile_error_node)
builder.add_node("confirm_profile", confirm_profile_node)

builder.add_edge(START, "load_memory")
builder.add_edge("load_memory", "process_profile")
builder.add_edge("process_profile", "decide_next_action")

builder.add_conditional_edges(
    "decide_next_action",
    route_profile,
    {
        "ask_missing_information": "ask_missing_information",
        "handle_profile_error": "handle_profile_error",
        "confirm_profile": "confirm_profile",
    },
)

builder.add_edge("ask_missing_information", END)
builder.add_edge("handle_profile_error", END)
builder.add_edge("confirm_profile", END)


connection = sqlite3.connect(
    "silverguard_checkpoints.db",
    check_same_thread=False,
)

checkpointer = SqliteSaver(connection)

intake_graph = builder.compile(
    checkpointer=checkpointer
)
