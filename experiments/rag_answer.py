import os

from dotenv import load_dotenv
from openai import OpenAI
from pinecone import Pinecone

load_dotenv()

# Nebius client
nebius = OpenAI(
    base_url="https://api.tokenfactory.nebius.com/v1/",
    api_key=os.getenv("NEBIUS_API_KEY")
)

# Pinecone client
pc = Pinecone(
    api_key=os.getenv("PINECONE_API_KEY")
)

index = pc.Index("silverguard")

question = "What is the Texas Medicaid resource limit for one person?"

# Create retrieval query
task = (
    "Given a question about Texas Medicaid long-term care policy, "
    "retrieve the policy passage that directly answers the question."
)

query_text = f"Instruct: {task}\nQuery: {question}"

# Embed the question
embedding_response = nebius.embeddings.create(
    model="Qwen/Qwen3-Embedding-8B",
    input=query_text
)

query_embedding = embedding_response.data[0].embedding

# Retrieve relevant policy
results = index.query(
    vector=query_embedding,
    top_k=3,
    include_metadata=True,
    namespace="texas-medicaid",
    filter={
        "state": {"$eq": "TX"},
        "program": {"$eq": "medicaid_ltc"}
    }
)

# Build context
context_parts = []

for match in results.matches:
    text = match.metadata["text"]
    document = match.metadata["document"]
    source = match.metadata["source"]
source_url = match.metadata["source_url"]

context_parts = []

for match in results.matches:
    context_parts.append(match.metadata["text"])

context = "\n\n---\n\n".join(context_parts)

# Ask the LLM to answer ONLY from retrieved policy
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

print("\nQUESTION:")
print(question)

answer = response.choices[0].message.content

top_source = results.matches[0].metadata


print("\nSILVERGUARD ANSWER:")
print(answer)

print("\nSOURCE:")
print(f"{top_source['source']}, {top_source['document']}")
print(top_source["source_url"])