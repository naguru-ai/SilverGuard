from pathlib import Path

text = Path(
    "data/tx_hhsc_e1200_income.txt"
).read_text(encoding="utf-8")

terms_start = text.find("E-1210 Other Terms")

chunks = {
    "general_income": text[:terms_start].strip(),
    "income_terms": text[terms_start:].strip(),
}

for name, chunk in chunks.items():
    print("\n" + "=" * 60)
    print(name.upper())
    print("Characters:", len(chunk))
    print("=" * 60)
    print(chunk)