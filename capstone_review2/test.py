import fitz
import easyocr
import torch
import ollama
import json
import re
import numpy as np
from pathlib import Path
from tqdm import tqdm

# ==========================
# CONFIG
# ==========================
RAW_FOLDER = "datasets/raw"
OUTPUT_FOLDER = "datasets/legal_texts"
MODEL = "llama3:8b"
CHUNK_SIZE = 3000

Path(OUTPUT_FOLDER).mkdir(parents=True, exist_ok=True)

print("🧠 Loading EasyOCR...")
reader = easyocr.Reader(['en'], gpu=torch.cuda.is_available())


# ==========================
# CLEAN TEXT
# ==========================
def clean_text(text):
    if not text:
        return ""

    text = re.sub(r"\?\[.*?\]", "", text)
    text = re.sub(r"!\[.*?\]", "", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


# ==========================
# EXTRACT TEXT (OCR + Native)
# ==========================
def extract_text_from_pdf(pdf_path):
    doc = fitz.open(pdf_path)
    full_text = ""

    for page in doc:
        text = page.get_text()

        # If no native text → use OCR
        if len(text.strip()) < 50:
            pix = page.get_pixmap(dpi=300)
            img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(
                pix.height, pix.width, pix.n
            )
            results = reader.readtext(img)

            for (_, t, _) in results:
                full_text += t + " "
        else:
            full_text += text

        full_text += "\n"

    doc.close()
    return full_text


# ==========================
# LLM SECTION EXTRACTION
# ==========================
def extract_sections_with_llm(chunk):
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
Only JSON.

Text:
{chunk}
"""

    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0}
    )

    return response["message"]["content"]


# ==========================
# PROCESS SINGLE PDF
# ==========================
def process_pdf(pdf_path):
    print(f"\n📄 Processing {pdf_path.name}")

    full_text = extract_text_from_pdf(pdf_path)

    if len(full_text.strip()) == 0:
        print("❌ No text extracted")
        return []

    chunks = [
        full_text[i:i + CHUNK_SIZE]
        for i in range(0, len(full_text), CHUNK_SIZE)
    ]

    all_sections = []

    for i, chunk in enumerate(tqdm(chunks)):
        print(f"🧠 Chunk {i+1}/{len(chunks)}")

        try:
            output = extract_sections_with_llm(chunk)
            parsed = json.loads(output)
            all_sections.extend(parsed)
        except:
            print("⚠ Skipping chunk due to JSON error")
            continue

    # Deduplicate by section_number
    unique = {}
    for sec in all_sections:
        if isinstance(sec, dict) and "section_number" in sec:
            unique[sec["section_number"]] = sec

    final_sections = list(unique.values())

    # Clean text
    for sec in final_sections:
        sec["text"] = clean_text(sec.get("text", ""))

    print(f"✅ Extracted {len(final_sections)} sections")
    return final_sections


# ==========================
# MAIN
# ==========================
def main():
    pdf_files = list(Path(RAW_FOLDER).glob("*.pdf"))

    if not pdf_files:
        print("❌ No PDFs found")
        return

    for pdf in pdf_files:
        sections = process_pdf(pdf)

        if not sections:
            continue

        output_file = Path(OUTPUT_FOLDER) / f"{pdf.stem}.json"

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(sections, f, indent=2, ensure_ascii=False)

        print(f"💾 Saved to {output_file}")

    print("\n🎉 ALL DONE")


if __name__ == "__main__":
    main()
