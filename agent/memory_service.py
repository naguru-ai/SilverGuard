import os

from dotenv import load_dotenv
from mem0 import MemoryClient


load_dotenv(".env")

client = MemoryClient(
    api_key=os.getenv("MEM0_API_KEY")
)


def save_confirmed_profile(user_id, profile):
    facts = []

    if profile.get("age") is not None:
        facts.append(f"The person is {profile['age']} years old.")

    if profile.get("state") is not None:
        facts.append(f"The person lives in {profile['state']}.")

    if profile.get("monthly_income") is not None:
        facts.append(
            f"The person's confirmed monthly gross income is "
            f"${profile['monthly_income']}."
        )

    if profile.get("countable_resources") is not None:
        facts.append(
            f"The person's confirmed countable resources are "
            f"${profile['countable_resources']}."
        )

    if profile.get("care_type") is not None:
        facts.append(
            f"The care type being considered is "
            f"{profile['care_type']}."
        )

    memory_text = " ".join(facts)

    return client.add(
        [{"role": "user", "content": memory_text}],
        user_id=user_id,
    )


def search_user_memory(user_id, query):
    return client.search(
        query,
        filters={"user_id": user_id},
    )
