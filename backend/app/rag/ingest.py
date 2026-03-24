from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct
from sentence_transformers import SentenceTransformer
import json
import uuid

COLLECTION_NAME = "medical_knowledge"

client = QdrantClient("localhost", port=6333)


def create_collection():
    client.recreate_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=384, distance=Distance.COSINE)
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
import os

def ingest():
    print("🧠 Loading embedding model...")
    model = SentenceTransformer("all-MiniLM-L6-v2")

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

    print("🧠 Generating embeddings...")
    start = time.time()

    vectors = model.encode([c["text"] for c in chunks])

    print(f"⏱ Embedding time: {time.time() - start:.2f}s")

    print("📦 Uploading to Qdrant...")

    points = [
        PointStruct(
            id=str(uuid.uuid4()),
            vector=vector.tolist(),
            payload=chunk
        )
        for chunk, vector in zip(chunks, vectors)
    ]

    client.upsert(collection_name=COLLECTION_NAME, points=points)

    print("✅ Ingestion complete!")


if __name__ == "__main__":
    create_collection()
    ingest()