import csv
import time

from eval_questions import questions
from silverguard_graph import graph


results_for_csv = []

answerable_total = 0
retrieval_correct = 0

fallback_total = 0
fallback_correct = 0

latencies = []


for item in questions:

    question = item["question"]

    initial_state = {
        "question": question,
        "retrieved_matches": [],
        "reranked_matches": [],
        "supported": False,
        "answer": "",
        "source": {}
    }

    print("\n" + "=" * 70)
    print(f"QUESTION {item['id']}: {question}")

    start_time = time.perf_counter()

    result = graph.invoke(initial_state)

    # Save context only when the question is supported
    if result["supported"]:
        reranked_context = "\n\n---\n\n".join(
            match["metadata"]["text"]
            for match in result["reranked_matches"]
        )
    else:
        reranked_context = ""

    latency = time.perf_counter() - start_time
    latencies.append(latency)

    actual_topic = None

    if result["source"]:
        actual_topic = result["source"].get("topic")

    # ---------------------------------------------
    # Score answerable questions
    # ---------------------------------------------

    if item["should_answer"]:

        answerable_total += 1

        passed = actual_topic == item["expected_topic"]

        if passed:
            retrieval_correct += 1

        status = "PASS" if passed else "FAIL"

        print("Expected topic:", item["expected_topic"])
        print("Actual topic:", actual_topic)
        print("Retrieval:", status)

    # ---------------------------------------------
    # Score unsupported questions
    # ---------------------------------------------

    else:

        fallback_total += 1

        passed = (
            not result["source"]
            and "could not determine" in result["answer"].lower()
        )

        if passed:
            fallback_correct += 1

        status = "PASS" if passed else "FAIL"

        print("Expected: FALLBACK")
        print("Actual topic:", actual_topic)
        print("Fallback:", status)

    print("Latency:", round(latency, 2), "seconds")
    print("Answer:", result["answer"])


    results_for_csv.append(
        {
            "id": item["id"],
            "question": question,
            "should_answer": item["should_answer"],
            "expected_topic": item["expected_topic"],
            "actual_topic": actual_topic,
            "pass": passed,
            "latency_seconds": round(latency, 2),
            "answer": result["answer"],
            "context": reranked_context
        }
    )


# --------------------------------------------------
# CALCULATE METRICS
# --------------------------------------------------

retrieval_accuracy = (
    retrieval_correct / answerable_total * 100
    if answerable_total > 0
    else 0
)

fallback_accuracy = (
    fallback_correct / fallback_total * 100
    if fallback_total > 0
    else 0
)

average_latency = (
    sum(latencies) / len(latencies)
    if latencies
    else 0
)


print("\n" + "=" * 70)
print("SILVERGUARD EVALUATION SUMMARY")
print("=" * 70)

print(
    f"Top-1 retrieval accuracy: "
    f"{retrieval_correct}/{answerable_total} "
    f"({retrieval_accuracy:.1f}%)"
)

print(
    f"Fallback accuracy: "
    f"{fallback_correct}/{fallback_total} "
    f"({fallback_accuracy:.1f}%)"
)

print(
    f"Average latency: "
    f"{average_latency:.2f} seconds"
)


# --------------------------------------------------
# SAVE RESULTS TO CSV
# --------------------------------------------------

with open(
    "evaluation_results.csv",
    "w",
    newline="",
    encoding="utf-8"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=[
            "id",
            "question",
            "should_answer",
            "expected_topic",
            "actual_topic",
            "pass",
            "latency_seconds",
            "answer",
            "context"
        ]
    )

    writer.writeheader()
    writer.writerows(results_for_csv)


print("\nSaved evaluation_results.csv")