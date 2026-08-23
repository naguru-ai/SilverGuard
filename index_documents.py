import os
from pathlib import Path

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

# --------------------------------------------------
# DOCUMENT 1: Appendix XII
# --------------------------------------------------

appendix_text = Path(
    "data/tx_hhsc_appendix_xii.txt"
).read_text(encoding="utf-8")

income_start = appendix_text.find(
    "Income — Maximum gross monthly income"
)

resources_start = appendix_text.find(
    "Resources — Maximum countable resources"
)

requirements_start = appendix_text.find(
    "Other Eligibility Requirements"
)

copayment_start = appendix_text.find(
    "Co-payment",
    requirements_start
)

hcbs_start = appendix_text.find(
    "Home and Community-Based Services\nBe 65"
)

appendix_chunks = {
    "income_limits":
        appendix_text[income_start:resources_start].strip(),

    "resources":
        appendix_text[resources_start:requirements_start].strip(),

    "nursing_requirements":
        appendix_text[requirements_start:copayment_start].strip(),

    "nursing_copayment":
        appendix_text[copayment_start:hcbs_start].strip(),

    "hcbs":
        appendix_text[hcbs_start:].strip()
}

# --------------------------------------------------
# DOCUMENT 2: E-1200 General Income
# --------------------------------------------------

income_text = Path(
    "data/tx_hhsc_e1200_income.txt"
).read_text(encoding="utf-8")

terms_start = income_text.find("E-1210 Other Terms")

general_income = income_text[:terms_start].strip()
terms_text = income_text[terms_start:].strip()

income_chunks = {
    "general_income": general_income
}

definitions = [
    ("calendar_quarter", "Calendar quarter"),
    ("child", "Child"),
    ("couple", "Couple"),
    ("ssi_benefit_rate", "Supplemental Security Income (SSI) benefit rate"),
    ("federal_benefit_rate", "Federal benefit rate"),
    ("shelter", "Shelter"),
    ("income_definition", "Income"),
    ("countable_income", "Countable income"),
    ("income_of_spouse", "Income of spouse")
]

positions = []

for key, label in definitions:
    marker = f"\n{label}\n"
    position = terms_text.find(marker)

    if position != -1:
        positions.append((key, label, position + 1))

for i, (key, label, start) in enumerate(positions):

    if i + 1 < len(positions):
        end = positions[i + 1][2]
    else:
        end = len(terms_text)

    chunk = terms_text[start:end].strip()

    income_chunks[key] = (
        "E-1210 Other Terms\n" + chunk
    )
    
# --------------------------------------------------
# BUILD RECORDS
# --------------------------------------------------

records = []

for topic, chunk in appendix_chunks.items():
    records.append(
        {
            "id": f"tx-appendix-xii-{topic}",
            "text": chunk,
            "metadata": {
                "state": "TX",
                "program": "medicaid_ltc",
                "topic": topic,
                "source": "Texas HHSC MEPD Handbook",
                "document": "Appendix XII",
                "revision": "26-1",
                "effective_date": "2026-01-01",
                "source_url": "https://fhb.hhs.texas.gov/handbooks/medicaid-elderly-people-disabilities-handbook/appendix-xii-nursing-facility-home-community-based-services-waiver-information"
            }
        }
    )

for topic, chunk in income_chunks.items():
    records.append(
        {
            "id": f"tx-e1200-{topic}",
            "text": chunk,
            "metadata": {
                "state": "TX",
                "program": "medicaid_ltc",
                "topic": topic,
                "source": "Texas HHSC MEPD Handbook",
                "document": "E-1200 General Income",
                "revision": "09-4",
                "effective_date": "2009-12-01",
                "source_url": "https://fhb.hhs.texas.gov/handbooks/medicaid-elderly-people-disabilities-handbook/e-1200-general-income"
            }
        }
    )

# --------------------------------------------------
# CLEAR OLD DATA
# --------------------------------------------------

index.delete(
    delete_all=True,
    namespace="texas-medicaid"
)

print("Old chunks removed")

# --------------------------------------------------
# CREATE EMBEDDINGS
# --------------------------------------------------

vectors = []

for record in records:

    response = nebius.embeddings.create(
        model="Qwen/Qwen3-Embedding-8B",
        input=record["text"]
    )

    embedding = response.data[0].embedding

    metadata = record["metadata"].copy()
    metadata["text"] = record["text"]

    vectors.append(
        {
            "id": record["id"],
            "values": embedding,
            "metadata": metadata
        }
    )

# --------------------------------------------------
# STORE IN PINECONE
# --------------------------------------------------

index.upsert(
    vectors=vectors,
    namespace="texas-medicaid"
)

print("Successfully stored", len(vectors), "semantic chunks")