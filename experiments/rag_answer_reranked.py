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

# --------------------------------------------------
# STEP 1: EMBED THE QUESTION
# --------------------------------------------------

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

# --------------------------------------------------
# STEP 2: RETRIEVE TOP 7 FROM PINECONE
# --------------------------------------------------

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

# --------------------------------------------------
# STEP 3: LLM RERANKING
# --------------------------------------------------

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
- Return the three best candidate IDs.

Passages:
{candidates}

Return ONLY three candidate IDs separated by commas.

Example:
C4,C2,C1
"""

rerank_response = nebius.chat.completions.create(
    model="Qwen/Qwen3-30B-A3B-Instruct-2507",
    messages=[
        {
            "role": "user",
            "content": rerank_prompt
        }
    ]
)

ranking_text = rerank_response.choices[0].message.content.strip()

ranking = [
    item.strip()
    for item in ranking_text.split(",")
]

candidate_lookup = {
    f"C{i}": match
    for i, match in enumerate(results.matches, start=1)
}

reranked_matches = []

for candidate_id in ranking:
    match = candidate_lookup.get(candidate_id)

    if match is not None:
        reranked_matches.append(match)

# --------------------------------------------------
# STEP 4: BUILD CONTEXT FROM RERANKED RESULTS
# --------------------------------------------------

context_parts = []

for match in reranked_matches:
    context_parts.append(match.metadata["text"])

context = "\n\n---\n\n".join(context_parts)

# --------------------------------------------------
# STEP 5: GENERATE GROUNDED ANSWER
# --------------------------------------------------

prompt = f"""
You are SilverGuard, a Texas Medicaid long-term care policy assistant.

Answer the user's question using ONLY the policy excerpts below.

Rules:
- Do not use outside knowledge.
- Do not make an official eligibility determination.
- If the excerpts do not contain enough information, say:
  "I could not determine that from the available Texas HHSC policy."
- Keep the answer concise.
- State the relevant rule clearly.
- Mention that Texas HHSC makes the official eligibility determination.

USER QUESTION:
{question}

POLICY EXCERPTS:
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

answer = response.choices[0].message.content

# --------------------------------------------------
# STEP 6: DISPLAY ANSWER + TRUSTED SOURCE
# --------------------------------------------------

top_source = reranked_matches[0].metadata

print("\nQUESTION:")
print(question)

print("\nSILVERGUARD ANSWER:")
print(answer)

print("\nSOURCE:")
print(f"{top_source['source']}, {top_source['document']}")
print(top_source["source_url"])

print("\nRERANKED TOPIC:")
print(top_source["topic"])