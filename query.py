import faiss
import json
import numpy as np
from sentence_transformers import SentenceTransformer

INDEX_PATH = "datasets/vector_db/it_act_index.faiss"
META_PATH = "datasets/vector_db/it_act_metadata.json"

print("🧠 Loading model...")
model = SentenceTransformer("all-MiniLM-L6-v2")

print("📦 Loading FAISS index...")
index = faiss.read_index(INDEX_PATH)

with open(META_PATH, "r", encoding="utf-8") as f:
    metadata = json.load(f)

def search(query, top_k=3):
    query_embedding = model.encode([query]).astype("float32")
    distances, indices = index.search(query_embedding, top_k)

    results = []
    for idx in indices[0]:
        results.append(metadata[idx])

    return results


# Test query
query = input("🔎 Enter your legal query: ")
results = search(query)

print("\n📜 Top Relevant Sections:\n")

for r in results:
    print(f"Section {r['section']} - {r['title']}")
    print("-" * 60)