import json
from pathlib import Path

# Paths
INPUT_PATH = "datasets/legal_texts/it_act.json"
OUTPUT_PATH = "datasets/legal_texts/it_act_enriched.json"

LAW_NAME = "Information Technology Act, 2000"
JURISDICTION = "India"
YEAR = 2000
LAW_CODE = "IT_ACT_2000"

# Load existing JSON
with open(INPUT_PATH, "r", encoding="utf-8") as f:
    sections = json.load(f)

enriched_sections = []

for sec in sections:
    section_number = str(sec.get("section_number", "")).strip()

    enriched = {
        "doc_id": f"{LAW_CODE}_SEC_{section_number}",
        "law_name": LAW_NAME,
        "section": section_number,
        "title": sec.get("title", "").strip(),
        "jurisdiction": JURISDICTION,
        "year": YEAR,
        "text": sec.get("text", "").strip()
    }

    enriched_sections.append(enriched)

# Save new file
Path("datasets/legal_texts").mkdir(parents=True, exist_ok=True)

with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
    json.dump(enriched_sections, f, indent=2, ensure_ascii=False)

print(f"✅ Metadata added to {len(enriched_sections)} sections")
print(f"📄 Saved to {OUTPUT_PATH}")