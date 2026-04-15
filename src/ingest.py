import os
import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

# ── CONFIG ────────────────────────────────────────────────────────────────────
DOCS_DIR      = "data/raw_docs"
CHROMA_DIR    = "chroma_db"
CHUNK_SIZE    = 300
CHUNK_OVERLAP = 50

# ── CHROMADB SETUP ────────────────────────────────────────────────────────────
# DefaultEmbeddingFunction uses all-MiniLM-L6-v2 via onnxruntime — no torch needed
embed_fn   = DefaultEmbeddingFunction()
client     = chromadb.PersistentClient(path=CHROMA_DIR)
collection = client.get_or_create_collection(
    name               = "incentive_plans",
    embedding_function = embed_fn
)

# ── CHUNKING ──────────────────────────────────────────────────────────────────
def chunk_text(text, size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    words  = text.split()
    chunks = []
    start  = 0
    while start < len(words):
        end = start + size
        chunks.append(" ".join(words[start:end]))
        start += size - overlap
    return chunks

def get_doc_type(filename):
    for dtype in ["plan_design", "eligibility", "payout_summary", "spm_config", "compliance"]:
        if filename.startswith(dtype):
            return dtype
    return "unknown"

# ── INGEST ────────────────────────────────────────────────────────────────────
total_chunks = 0

for filename in sorted(os.listdir(DOCS_DIR)):
    if not filename.endswith(".txt"):
        continue

    with open(os.path.join(DOCS_DIR, filename), "r") as f:
        text = f.read()

    chunks   = chunk_text(text)
    doc_type = get_doc_type(filename)
    doc_name = filename.replace(".txt", "")

    for i, chunk in enumerate(chunks):
        collection.upsert(                  # ChromaDB calls embed_fn internally
            ids       = [f"{doc_name}_chunk_{i}"],
            documents = [chunk],
            metadatas = [{"doc_type": doc_type, "source": filename, "chunk_index": i}]
        )
        total_chunks += 1

print(f"✅ Ingested {total_chunks} chunks into ChromaDB")
print(f"   Collection size: {collection.count()} chunks stored")