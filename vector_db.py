import json
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from pathlib import Path

# ==========================
# CONFIG
# ==========================
INPUT_PATH = "datasets/legal_texts/it_act_enriched.json"
INDEX_PATH = "datasets/vector_db/it_act_index.faiss"
META_PATH = "datasets/vector_db/it_act_metadata.json"

Path("datasets/vector_db").mkdir(parents=True, exist_ok=True)

print("🧠 Loading embedding model...")
model = SentenceTransformer("all-MiniLM-L6-v2")

print("📄 Loading legal sections...")
with open(INPUT_PATH, "r", encoding="utf-8") as f:
    sections = json.load(f)

texts = []
metadata = []

for sec in sections:
    combined_text = f"""
    Law: {sec['law_name']}
    Section: {sec['section']}
    Title: {sec['title']}
    Content: {sec['text']}
    """

    texts.append(combined_text)
    metadata.append(sec)

print(f"🔢 Generating embeddings for {len(texts)} sections...")

embeddings = model.encode(texts, show_progress_bar=True)

embeddings = np.array(embeddings).astype("float32")

dimension = embeddings.shape[1]

print("📦 Creating FAISS index...")
index = faiss.IndexFlatL2(dimension)
index.add(embeddings)

faiss.write_index(index, INDEX_PATH)

# Save metadata separately
with open(META_PATH, "w", encoding="utf-8") as f:
    json.dump(metadata, f, indent=2, ensure_ascii=False)

print("🎉 Vector DB created successfully!")
print(f"📄 Index saved at: {INDEX_PATH}")
print(f"📄 Metadata saved at: {META_PATH}")