import os
from dotenv import load_dotenv
load_dotenv()

from qdrant_client import QdrantClient, models
from fastembed import TextEmbedding, SparseTextEmbedding

COLLECTION_NAME = os.getenv("QDRANT_COLLECTION", "medical_knowledge")
QDRANT_URL = os.getenv("QDRANT_URL", "localhost")
QDRANT_PORT_STR = os.getenv("QDRANT_PORT")
QDRANT_PORT = int(QDRANT_PORT_STR) if QDRANT_PORT_STR else None
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

if QDRANT_URL.startswith("http://") or QDRANT_URL.startswith("https://"):
    client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY, timeout=60.0)
else:
    client = QdrantClient(host=QDRANT_URL, port=QDRANT_PORT or 6333, api_key=QDRANT_API_KEY, timeout=60.0)
dense_model = TextEmbedding("sentence-transformers/all-MiniLM-L6-v2")
sparse_model = SparseTextEmbedding("Qdrant/bm25")


def build_queries(symptoms, diagnosis, medications, patient_conditions=None, patient_meds=None):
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

    # Patient's Medical History Conditions
    if patient_conditions:
        for cond in patient_conditions:
            if cond:
                queries.append(f"{cond} contraindications safety warnings")

    # Patient's Current Medications
    if patient_meds:
        for med in patient_meds:
            if med:
                med_name = med.split()[0]
                queries.append(f"{med_name} interactions contraindications")

    return queries


def retrieve_chunks(symptoms, diagnosis, medications, patient_conditions=None, patient_meds=None, top_k=15):
    queries = build_queries(symptoms, diagnosis, medications, patient_conditions, patient_meds)
    
    if not queries:
        return []

    # Encode all dense and sparse vectors at once (batching model execution)
    dense_vectors = list(dense_model.embed(queries))
    sparse_vectors = list(sparse_model.embed(queries))

    # Build Qdrant batch requests with Hybrid Search (RRF)
    requests = []
    for dense_vec, sparse_vec in zip(dense_vectors, sparse_vectors):
        requests.append(
            models.QueryRequest(
                prefetch=[
                    models.Prefetch(
                        query=dense_vec.tolist(), 
                        using="dense", 
                        limit=top_k
                    ),
                    models.Prefetch(
                        query=models.SparseVector(
                            indices=sparse_vec.indices.tolist(),
                            values=sparse_vec.values.tolist()
                        ),
                        using="sparse",
                        limit=top_k
                    )
                ],
                query=models.FusionQuery(fusion=models.Fusion.RRF),
                limit=top_k,
                with_payload=True
            )
        )

    # Execute all queries in one network call
    batch_responses = client.query_batch_points(
        collection_name=COLLECTION_NAME, 
        requests=requests
    )

    results = []
    for response in batch_responses:
        for point in response.points:
            # Emit payload combined with the score and ID
            chunk = dict(point.payload)
            chunk["_score"] = point.score
            chunk["_id"] = point.id
            results.append(chunk)

    # Deduplicate by ID instead of text string
    seen = set()
    unique = []
    for r in results:
        if r["_id"] not in seen:
            seen.add(r["_id"])
            unique.append(r)

    # Sort the deduplicated results by score (highest first)
    unique.sort(key=lambda x: x.get("_score", 0), reverse=True)

    return unique