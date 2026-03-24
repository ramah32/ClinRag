from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer

COLLECTION_NAME = "medical_knowledge"

client = QdrantClient("localhost", port=6333)
model = SentenceTransformer("all-MiniLM-L6-v2")


def build_queries(symptoms, diagnosis, medications):
    queries = []

    # Symptoms
    for s in symptoms:
        if s:
            queries.append(f"{s} symptoms causes treatment")

    # Diagnosis
    if diagnosis:
        queries.append(f"{diagnosis} symptoms treatment")

    # Medications
    for med in medications:
        med_name = med.split()[0]  # extract name

        queries.append(f"{med_name} dosage")
        queries.append(f"{med_name} indications")
        queries.append(f"{med_name} interactions")
        queries.append(f"{med_name} contraindications")

    return queries


def retrieve_chunks(symptoms, diagnosis, medications, top_k=15):
    queries = build_queries(symptoms, diagnosis, medications)

    results = []

    for q in queries:
        vector = model.encode(q).tolist()

        hits = client.query_points(
            collection_name=COLLECTION_NAME,
            query=vector,
            limit=top_k
        )

        results.extend([point.payload for point in hits.points])

    # Deduplicate
    seen = set()
    unique = []
    for r in results:
        if r["text"] not in seen:
            seen.add(r["text"])
            unique.append(r)

    return unique