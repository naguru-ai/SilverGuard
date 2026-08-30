from uuid import uuid4

from langgraph.types import Command

from agent.intake_graph import intake_graph


def run_test():

    thread_id = f"test-{uuid4()}"

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    # TURN 1
    first = intake_graph.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "My mother is 79, lives in Texas, gets about "
                        "$2,400 a month, and we're looking at nursing home care."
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
        config=config,
    )

    print("\nTURN 1")
    print(first["assistant_response"])

    assert first["age"] == 79
    assert first["missing_fields"] == ["countable_resources"]

    # TURN 2: same case/thread
    second = intake_graph.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "She has about $1,500 in countable resources."
                    ),
                }
            ]
        },
        config=config,
    )

    print("\nTURN 2 STATE")
    print({
        "state": second.get("state"),
        "age": second.get("age"),
        "monthly_income": second.get("monthly_income"),
        "countable_resources": second.get("countable_resources"),
        "care_type": second.get("care_type"),
        "texas_resident": second.get("texas_resident"),
    })

    assert second["state"] == "TX"
    assert second["age"] == 79
    assert second["monthly_income"] == 2400
    assert second["countable_resources"] == 1500
    assert second["care_type"] == "nursing_facility"
    assert second["texas_resident"] is True
    assert second["missing_fields"] == []

    # Graph should now be paused for human confirmation.
    assert "__interrupt__" in second

    print("\nPROFILE CONFIRMATION INTERRUPT")
    print(second["__interrupt__"])

    # Human confirms.
    final = intake_graph.invoke(
        Command(resume="confirm"),
        config=config,
    )

    assert final["profile_confirmed"] is True
    assert final["next_action"] == "profile_confirmed"

    print("\nAFTER CONFIRMATION")
    print(final["assistant_response"])

    print("\nPersistent multi-turn + HIL test passed.")


if __name__ == "__main__":
    run_test()
