from pathlib import Path

text = Path(
    "data/tx_hhsc_appendix_xii.txt"
).read_text(encoding="utf-8")

income_start = text.find("Income — Maximum gross monthly income")
resources_start = text.find("Resources — Maximum countable resources")
requirements_start = text.find("Other Eligibility Requirements")
copayment_start = text.find("Co-payment", requirements_start)
hcbs_start = text.find("Home and Community-Based Services\nBe 65")

chunks = {
    "income": text[income_start:resources_start].strip(),
    "resources": text[resources_start:requirements_start].strip(),
    "nursing_requirements": text[requirements_start:copayment_start].strip(),
    "nursing_copayment": text[copayment_start:hcbs_start].strip(),
    "hcbs": text[hcbs_start:].strip(),
}

for name, chunk in chunks.items():
    print("\n" + "=" * 60)
    print(name.upper())
    print("=" * 60)
    print(chunk)