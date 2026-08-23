import os
from typing import TypedDict

from dotenv import load_dotenv
from openai import OpenAI
from pinecone import Pinecone
from langgraph.graph import StateGraph, START, END

load_dotenv()


# --------------------------------------------------
# CONNECTIONS
# --------------------------------------------------

nebius = OpenAI(
    base_url="https://api.tokenfactory.nebius.com/v1/",
    api_key=os.getenv("NEBIUS_API_KEY")
)

pc = Pinecone(
    api_key=os.getenv("PINECONE_API_KEY")
)

index = pc.Index("silverguard")


# --------------------------------------------------
# LANGGRAPH STATE
# --------------------------------------------------

class SilverGuardState(TypedDict):
    question: str
    retrieved_matches: list
    reranked_matches: list
    supported: bool
    answer: str
    source: dict


# --------------------------------------------------
# NODE 1: RETRIEVE
# --------------------------------------------------

def retrieve_policy(state: SilverGuardState):

    question = state["question"]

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

    retrieved_matches = []

    for match in results.matches:
        retrieved_matches.append(
            {
                "id": match.id,
                "score": match.score,
                "metadata": match.metadata
            }
        )

    return {
        "retrieved_matches": retrieved_matches
    }

def rerank_policy(state: SilverGuardState):

    question = state["question"]
    retrieved_matches = state["retrieved_matches"]

    candidate_parts = []

    for i, match in enumerate(retrieved_matches, start=1):
        metadata = match["metadata"]

        candidate_parts.append(
            f"""
C{i}
Document: {metadata['document']}
Topic: {metadata['topic']}
Passage:
{metadata['text']}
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

    ranking = [
        item.strip()
        for item in ranking_text.split(",")
    ]

    candidate_lookup = {
        f"C{i}": match
        for i, match in enumerate(retrieved_matches, start=1)
    }

    reranked_matches = []

    for candidate_id in ranking:
        match = candidate_lookup.get(candidate_id)

        if match is not None:
            reranked_matches.append(match)

    return {
        "reranked_matches": reranked_matches
    }

def check_support(state: SilverGuardState):

    question = state["question"]
    reranked_matches = state["reranked_matches"]

    passages = "\n\n---\n\n".join(
        match["metadata"]["text"]
        for match in reranked_matches
    )

    prompt = f"""
Determine whether the supplied Texas HHSC policy passages contain
enough information to answer the user's question.

Return ONLY YES or NO.

Rules:
- Say YES only if the answer is directly supported by the passages.
- If the question asks about another state's policy, say NO.
- Do not use outside knowledge.

QUESTION:
{question}

POLICY PASSAGES:
{passages}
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

    verdict = response.choices[0].message.content.strip().upper()

    return {
        "supported": verdict.startswith("YES")
    }


def route_support(state: SilverGuardState):

    if state["supported"]:
        return "answer"

    return "fallback"


def fallback_answer(state: SilverGuardState):

    return {
        "answer": (
            "I could not determine that from the available "
            "Texas HHSC policy."
        ),
        "source": {}
    }

def generate_answer(state: SilverGuardState):

    question = state["question"]
    reranked_matches = state["reranked_matches"]

    context_parts = []

    for match in reranked_matches:
        context_parts.append(
            match["metadata"]["text"]
        )

    context = "\n\n---\n\n".join(context_parts)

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

    top_source = reranked_matches[0]["metadata"]

    source = {
        "source": top_source["source"],
        "document": top_source["document"],
        "source_url": top_source["source_url"],
        "topic": top_source["topic"]
    }

    return {
        "answer": answer,
        "source": source
    }

# --------------------------------------------------
# TEMPORARY TEST
# --------------------------------------------------

# --------------------------------------------------
# BUILD LANGGRAPH
# --------------------------------------------------

builder = StateGraph(SilverGuardState)

builder.add_node("retrieve", retrieve_policy)
builder.add_node("rerank", rerank_policy)
builder.add_node("check_support", check_support)
builder.add_node("answer", generate_answer)
builder.add_node("fallback", fallback_answer)

builder.add_edge(START, "retrieve")
builder.add_edge("retrieve", "rerank")
builder.add_edge("rerank", "check_support")

builder.add_conditional_edges(
    "check_support",
    route_support,
    {
        "answer": "answer",
        "fallback": "fallback"
    }
)

builder.add_edge("answer", END)
builder.add_edge("fallback", END)

graph = builder.compile()


# --------------------------------------------------
# TEST THE GRAPH
# --------------------------------------------------

if __name__ == "__main__":

    initial_state = {
        "question": "For Texas Medicaid, what does countable income mean?",
        "retrieved_matches": [],
        "reranked_matches": [],
        "supported": False,
        "answer": "",
        "source": {}
    }

    result = graph.invoke(initial_state)

    print("\nSILVERGUARD ANSWER:")
    print(result["answer"])

    if result["source"]:
        print("\nSOURCE:")
        print(
            result["source"]["source"],
            "-",
            result["source"]["document"]
        )
        print(result["source"]["source_url"])

        print("\nTOPIC:")
        print(result["source"]["topic"])

    else:
        print("\nSOURCE:")
        print("No supporting source found in the Texas HHSC corpus.")