import os

from dotenv import load_dotenv
from openai import OpenAI
from pinecone import Pinecone

load_dotenv()

# Connect to Nebius
nebius = OpenAI(
    base_url="https://api.tokenfactory.nebius.com/v1/",
    api_key=os.getenv("NEBIUS_API_KEY")
)

# Connect to Pinecone
pc = Pinecone(
    api_key=os.getenv("PINECONE_API_KEY")
)

index = pc.Index("silverguard")

question = "For Texas Medicaid, what does countable income mean?"

# -----------------------------
# STEP 1: Dense retrieval
# -----------------------------

task = (
    "Given a question about Texas Medicaid long-term care policy, "
    "retrieve the policy passage that directly answers the question."
)

query_text = f"Instruct: {task}\nQuery: {question}"

embedding_response = nebius.embeddings.create(
    model="Qwen/Qwen3-Embedding-8B",
    input=query_text
)

query_embedding = embedding_response.data[0].embedding

results = index.query(
    vector=query_embedding,
    top_k=7,
    include_metadata=True,
    namespace="texas-medicaid",
    filter={
        "state": {"$eq": "TX"},
        "program": {"$eq": "medicaid_ltc"}
    }
)

# -----------------------------
# STEP 2: Build reranker prompt
# -----------------------------

candidate_parts = []

for i, match in enumerate(results.matches, start=1):
    candidate_parts.append(
        f"""
C{i}
Document: {match.metadata['document']}
Topic: {match.metadata['topic']}
Passage:
{match.metadata['text']}
"""
    )

candidates = "\n---\n".join(candidate_parts)

rerank_prompt = f"""
You are reranking retrieved Texas Medicaid policy passages.

Question:
{question}

Rank the passages according to how directly they answer the question.

Important:
- Prefer a passage containing the exact definition or rule being asked about.
- Do not rank a passage highly merely because it contains related Medicaid words.
- The best passage should directly allow the user's question to be answered.

Passages:
{candidates}

Return ONLY the candidate IDs from best to worst,
separated by commas.

Example:
C4,C2,C1,C3
"""

response = nebius.chat.completions.create(
    model="Qwen/Qwen3-30B-A3B-Instruct-2507",
    messages=[
        {
            "role": "user",
            "content": rerank_prompt
        }
    ]
)

ranking_text = response.choices[0].message.content.strip()

print("LLM ranking:", ranking_text)

# -----------------------------
# STEP 3: Display reranked order
# -----------------------------

ranking = [
    item.strip()
    for item in ranking_text.split(",")
]

candidate_lookup = {
    f"C{i}": match
    for i, match in enumerate(results.matches, start=1)
}

for rank, candidate_id in enumerate(ranking, start=1):

    match = candidate_lookup.get(candidate_id)

    if match is None:
        continue

    print("\n" + "=" * 60)
    print(f"RERANKED RESULT {rank}")
    print("Original candidate:", candidate_id)
    print("Document:", match.metadata["document"])
    print("Topic:", match.metadata["topic"])
    print("=" * 60)