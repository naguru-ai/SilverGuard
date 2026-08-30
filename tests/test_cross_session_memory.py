import time
from uuid import uuid4

from langgraph.types import Command

from agent.intake_graph import intake_graph
from agent.memory_service import search_user_memory


def run_test():
    user_id = f"silverguard-user-{uuid4()}"

    session_a = {
        "configurable": {
            "thread_id": f"session-a-{uuid4()}"
        }
    }

    session_b = {
        "configurable": {
            "thread_id": f"session-b-{uuid4()}"
        }
    }

    # -----------------------------
    # SESSION A
    # -----------------------------

    first = intake_graph.invoke(
        {
            "user_id": user_id,
            "memory_context": [],
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "My mother is 79, lives in Texas, gets about "
                        "$2,400 a month, has about $1,500 in countable "
                        "resources, and needs nursing home care."
                    ),
                }
            ],
            "state": None,
            "age": None,
            "monthly_income": None,
            "countable_resources": None,
            "care_type": None,
            "disability_status": None,
            "texas_resident": None,
            "missing_fields": [],
            "profile_errors": [],
            "profile_confirmed": False,
            "next_action": None,
            "assistant_response": None,
        },
        config=session_a,
    )

    assert "__interrupt__" in first

    confirmed = intake_graph.invoke(
        Command(resume="confirm"),
        config=session_a,
    )

    assert confirmed["profile_confirmed"] is True

    print("\nSESSION A")
    print("Profile confirmed and sent to Mem0.")

    # Wait until Mem0 finishes indexing.
    memory_ready = False

    for attempt in range(1, 11):
        memories = search_user_memory(
            user_id=user_id,
            query=(
                "What do you remember about this person's "
                "age, income, resources, and care needs?"
            ),
        )

        if memories.get("results"):
            memory_ready = True
            break

        print(f"Waiting for Mem0 indexing... {attempt}")
        time.sleep(2)

    assert memory_ready

    # -----------------------------
    # SESSION B
    # Different LangGraph thread
    # -----------------------------

    second = intake_graph.invoke(
        {
            "user_id": user_id,
            "memory_context": [],
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "I'd like to talk about this case again."
                    ),
                }
            ],
            "state": None,
            "age": None,
            "monthly_income": None,
            "countable_resources": None,
            "care_type": None,
            "disability_status": None,
            "texas_resident": None,
            "missing_fields": [],
            "profile_errors": [],
            "profile_confirmed": False,
            "next_action": None,
            "assistant_response": None,
        },
        config=session_b,
    )

    print("\nSESSION B MEMORY CONTEXT")
    print(second["memory_context"])

    assert second["memory_context"]

    print("\nCross-session Mem0 test passed.")


if __name__ == "__main__":
    run_test()
