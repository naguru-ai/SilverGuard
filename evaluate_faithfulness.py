import csv
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

nebius = OpenAI(
    base_url="https://api.tokenfactory.nebius.com/v1/",
    api_key=os.getenv("NEBIUS_API_KEY")
)

rows = list(
    csv.DictReader(
        open(
            "evaluation_results.csv",
            encoding="utf-8"
        )
    )
)

faithful_count = 0
evaluated_count = 0

results = []


for row in rows:

    # Skip fallback questions because they intentionally
    # have no supporting policy context.
    if row["should_answer"].lower() != "true":
        continue

    question = row["question"]
    answer = row["answer"]
    context = row["context"]

    prompt = f"""
You are evaluating the faithfulness of a RAG answer.

Determine whether every material factual claim in the ANSWER
is supported by the POLICY CONTEXT.

Do not judge whether the answer is helpful or complete.
Only judge whether its factual claims are grounded in the context.

Return ONLY one of these:

FAITHFUL
NOT_FAITHFUL

QUESTION:
{question}

ANSWER:
{answer}

POLICY CONTEXT:
{context}
"""

    response = nebius.chat.completions.create(
        model="Qwen/Qwen3-30B-A3B-Instruct-2507",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    verdict = (
        response.choices[0]
        .message.content
        .strip()
        .upper()
    )

    faithful = verdict.startswith("FAITHFUL")

    evaluated_count += 1

    if faithful:
        faithful_count += 1

    results.append(
        {
            "id": row["id"],
            "question": question,
            "faithful": faithful,
            "verdict": verdict
        }
    )

    print(
        f"Question {row['id']}:",
        "PASS" if faithful else "FAIL"
    )


faithfulness = (
    faithful_count / evaluated_count * 100
)

print("\n" + "=" * 70)
print("FAITHFULNESS SUMMARY")
print("=" * 70)

print(
    f"Faithful answers: "
    f"{faithful_count}/{evaluated_count} "
    f"({faithfulness:.1f}%)"
)