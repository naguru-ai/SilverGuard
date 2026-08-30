import time
from uuid import uuid4

from agent.memory_service import (
    save_confirmed_profile,
    search_user_memory,
)


def run_test():
    user_id = f"silverguard-test-{uuid4()}"

    confirmed_profile = {
        "state": "TX",
        "age": 79,
        "monthly_income": 2400,
        "countable_resources": 1500,
        "care_type": "nursing_facility",
        "texas_resident": True,
    }

    print("\nWRITING CONFIRMED PROFILE")

    write_result = save_confirmed_profile(
        user_id=user_id,
        profile=confirmed_profile,
    )

    print(write_result)

    memories = None

    for attempt in range(1, 11):
        print(f"\nMemory search attempt {attempt}...")

        memories = search_user_memory(
            user_id=user_id,
            query=(
                "What do you remember about the person's "
                "age, income, resources, and care needs?"
            ),
        )

        print(memories)

        results = memories.get("results", [])

        if results:
            break

        time.sleep(2)

    assert memories is not None
    assert memories.get("results")

    print("\nMem0 write/read test passed.")


if __name__ == "__main__":
    run_test()
