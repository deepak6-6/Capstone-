import fitz  # PyMuPDF
import easyocr
import torch
import ollama
import json
from pathlib import Path
from tqdm import tqdm
import numpy as np

# ==========================
# CONFIG
# ==========================
PDF_PATH = "datasets/raw/it_act.pdf"
OUTPUT_PATH = "datasets/legal_texts/it_act.json"
MODEL = "llama3:8b"
CHUNK_SIZE = 3000  # Safe for 6GB GPU

Path("datasets/legal_texts").mkdir(parents=True, exist_ok=True)

# ==========================
# STEP 1: OCR using PyMuPDF
# ==========================
print("📄 Opening PDF with PyMuPDF...")
doc = fitz.open(PDF_PATH)

print("🧠 Initializing EasyOCR...")
reader = easyocr.Reader(['en'], gpu=torch.cuda.is_available())

full_text = ""

print("🔍 Running OCR on pages...")

for page in tqdm(doc):
    pix = page.get_pixmap(dpi=300)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(
        pix.height, pix.width, pix.n
    )

    results = reader.readtext(img)

    for (_, text, _) in results:
        full_text += text + " "

    full_text += "\n"

doc.close()

print(f"\n✅ OCR extracted {len(full_text)} characters")

if len(full_text.strip()) == 0:
    print("❌ OCR failed — no text extracted")
    exit()

# ==========================
# STEP 2: Chunk Text
# ==========================
chunks = [
    full_text[i:i + CHUNK_SIZE]
    for i in range(0, len(full_text), CHUNK_SIZE)
]

print(f"📦 Split into {len(chunks)} chunks")

# ==========================
# STEP 3: LLM Extraction
# ==========================
all_sections = []

def extract_sections(chunk):
    prompt = f"""
You are a legal document parser.

Extract ALL legal sections from the following text.

For each section return:
- section_number
- title
- text

Return STRICT JSON.
Start with [ and end with ].
No explanation.
No markdown.
Only JSON.

Text:
{chunk}
"""
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        options={
            "temperature": 0,
            "num_predict": 2048
        }
    )

    return response["message"]["content"]

print("🤖 Processing chunks with llama3:8b")

for i, chunk in enumerate(tqdm(chunks)):
    print(f"\n🧠 Chunk {i+1}/{len(chunks)}")

    output = extract_sections(chunk)

    try:
        parsed = json.loads(output)
        all_sections.extend(parsed)
        print("✅ JSON parsed")
    except:
        print("⚠ JSON failed — retrying...")
        retry_output = extract_sections(chunk)

        try:
            parsed = json.loads(retry_output)
            all_sections.extend(parsed)
            print("✅ JSON parsed after retry")
        except:
            print("❌ Skipping chunk")
            continue

# ==========================
# STEP 4: Deduplicate
# ==========================
unique_sections = {}

for sec in all_sections:
    if isinstance(sec, dict) and "section_number" in sec:
        unique_sections[sec["section_number"]] = sec

final_sections = list(unique_sections.values())

# ==========================
# STEP 5: Save
# ==========================
with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
    json.dump(final_sections, f, indent=2, ensure_ascii=False)

print("\n🎉 DONE")
print(f"📄 Saved {len(final_sections)} sections to {OUTPUT_PATH}")