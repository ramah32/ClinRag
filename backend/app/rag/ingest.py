import os
from qdrant_client import QdrantClient, models
from fastembed import TextEmbedding, SparseTextEmbedding
import json
import uuid
import itertools

COLLECTION_NAME = os.getenv("QDRANT_COLLECTION", "medical_knowledge")
QDRANT_URL = os.getenv("QDRANT_URL", "localhost")
QDRANT_PORT_STR = os.getenv("QDRANT_PORT")
QDRANT_PORT = int(QDRANT_PORT_STR) if QDRANT_PORT_STR else None
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

if QDRANT_URL.startswith("http://") or QDRANT_URL.startswith("https://"):
    client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY, timeout=60.0)
else:
    client = QdrantClient(host=QDRANT_URL, port=QDRANT_PORT or 6333, api_key=QDRANT_API_KEY, timeout=60.0)

def create_collection():
    client.recreate_collection(
        collection_name=COLLECTION_NAME,
        vectors_config={
            "dense": models.VectorParams(size=384, distance=models.Distance.COSINE)
        },
        sparse_vectors_config={
            "sparse": models.SparseVectorParams(modifier=models.Modifier.IDF)
        }
    )


def chunk_medication(med):
    chunks = []
    name = med["name"]

    chunks.append({
        "text": f"{name} is used for {', '.join(med['indications'])}.",
        "type": "medication",
        "name": name
    })
    if med.get("interactions"):
        chunks.append({
            "text": f"{name} interacts with {', '.join(med['interactions'])}.",
            "type": "medication",
            "name": name,
            "category": "interaction"
        })

    for group, dose in med["dosage"].items():
        chunks.append({
            "text": f"{name} dosage for {group}: {dose}.",
            "type": "medication",
            "name": name,
            "group": group
        })

    if med["contraindications"]:
        chunks.append({
            "text": f"{name} should not be used in {', '.join(med['contraindications'])}.",
            "type": "medication",
            "name": name
        })

    return chunks


def chunk_disease(d):
    return [{
        "text": f"{d['name']} presents with {', '.join(d['symptoms'])}. Treatment includes {', '.join(d['treatment'])}. {d['notes']}",
        "type": "disease",
        "name": d["name"]
    }]


def chunk_rule(r):
    return [{
        "text": r["text"],
        "type": "rule"
    }]


import time

def ingest():
    print("🧠 Loading embedding models (Dense & Sparse)...")
    dense_model = TextEmbedding("sentence-transformers/all-MiniLM-L6-v2")
    sparse_model = SparseTextEmbedding("Qdrant/bm25")

    print("📂 Loading JSON files...")
    base_dir = os.path.dirname(os.path.abspath(__file__))

    with open(os.path.join(base_dir, "docs/medications.json")) as f:
        meds = json.load(f)

    with open(os.path.join(base_dir, "docs/diseases.json")) as f:
        diseases = json.load(f)

    with open(os.path.join(base_dir, "docs/rules.json")) as f:
        rules = json.load(f)

    chunks = []
    print("🧱 Chunking data...")

    for m in meds:
        chunks.extend(chunk_medication(m))
    for d in diseases:
        chunks.extend(chunk_disease(d))
    for r in rules:
        chunks.extend(chunk_rule(r))

    print(f"✅ Total chunks: {len(chunks)}")
    start = time.time()

    batch_size = 100
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i:i + batch_size]
        texts = [c["text"] for c in batch]
        
        print(f"🧠 Encoding batch {i // batch_size + 1}/{(len(chunks) + batch_size - 1) // batch_size}...")
        dense_vectors = list(dense_model.embed(texts))
        sparse_vectors = list(sparse_model.embed(texts))
        
        points = []
        for chunk, dense_vec, sparse_vec in zip(batch, dense_vectors, sparse_vectors):
            # Deterministic UUID based on chunk text
            chunk_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, chunk["text"]))
            
            points.append(models.PointStruct(
                id=chunk_id,
                vector={
                    "dense": dense_vec.tolist(),
                    "sparse": models.SparseVector(
                        indices=sparse_vec.indices.tolist(), 
                        values=sparse_vec.values.tolist()
                    )
                },
                payload=chunk
            ))
            
        print("📦 Uploading batch to Qdrant...")
        client.upsert(collection_name=COLLECTION_NAME, points=points)

    print(f"⏱ Total embedding & ingestion time: {time.time() - start:.2f}s")
    print("✅ Ingestion complete!")

if __name__ == "__main__":
    create_collection()
    ingest()