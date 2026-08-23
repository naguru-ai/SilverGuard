import os

from dotenv import load_dotenv
from openai import OpenAI
from pinecone import Pinecone
from rank_bm25 import BM25Okapi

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

# Question we want to retrieve policy for
question = "For Texas Medicaid, what does countable income mean?"

# Convert the question into an embedding
task = (
    "Given a question about Texas Medicaid long-term care policy, "
    "retrieve the policy passage that directly answers the question."
)

query_text = f"Instruct: {task}\nQuery: {question}"

response = nebius.embeddings.create(
    model="Qwen/Qwen3-Embedding-8B",
    input=query_text
)

query_embedding = response.data[0].embedding

# Search Pinecone
results = index.query(
    vector=query_embedding,
    top_k=15,
    include_metadata=True,
    namespace="texas-medicaid",
    filter={
        "state": {"$eq": "TX"},
        "program": {"$eq": "medicaid_ltc"}
    }
)

print("QUESTION:")
print(question)

# Build a BM25 index over the retrieved policy chunks
candidate_texts = [
    match.metadata["text"]
    for match in results.matches
]

tokenized_corpus = [
    text.lower().split()
    for text in candidate_texts
]

bm25 = BM25Okapi(tokenized_corpus)

tokenized_query = question.lower().replace("?", "").split()

bm25_scores = bm25.get_scores(tokenized_query)

reranked = []

for match, bm25_score in zip(results.matches, bm25_scores):
    reranked.append(
        {
            "match": match,
            "semantic_score": match.score,
            "bm25_score": float(bm25_score)
        }
    )

# Sort by BM25 first for this test
reranked.sort(
    key=lambda item: item["bm25_score"],
    reverse=True
)

for i, item in enumerate(reranked, start=1):
    match = item["match"]

    print("\n" + "=" * 60)
    print(f"RESULT {i}")
    print("Semantic score:", item["semantic_score"])
    print("BM25 score:", item["bm25_score"])
    print("Document:", match.metadata["document"])
    print("Topic:", match.metadata["topic"])
    print("=" * 60)