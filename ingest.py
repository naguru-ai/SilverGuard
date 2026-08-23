import requests
from bs4 import BeautifulSoup
from pathlib import Path

documents = [
    {
        "url": "https://fhb.hhs.texas.gov/book/export/html/22951",
        "output": "data/tx_hhsc_appendix_xii.txt"
    },
    {
        "url": "https://fhb.hhs.texas.gov/book/export/html/305456",
        "output": "data/tx_hhsc_e1200_income.txt"
    }
]

for document in documents:
    response = requests.get(document["url"], timeout=30)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()

    text = soup.get_text(separator="\n", strip=True)

    # Remove navigation from the E-1200 page
    if "tx_hhsc_e1200_income.txt" in document["output"]:
        body_start = text.find("Body\nRevision")

        if body_start != -1:
            text = "E-1200, General Income\n" + text[body_start:]

    output_file = Path(document["output"])
    output_file.write_text(text, encoding="utf-8")

    print("Downloaded:", output_file)
    print("Characters saved:", len(text))