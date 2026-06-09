import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient, models
from fastembed import TextEmbedding, SparseTextEmbedding
import json
import uuid
import csv
import time

# Load env variables from backend/.env relative to this file
base_dir = os.path.dirname(os.path.abspath(__file__))
dotenv_path = os.path.join(base_dir, "..", "..", ".env")
load_dotenv(dotenv_path)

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


# --- JSON Chunking Functions ---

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
        "type": "rule",
        "category": r.get("category", "general")
    }]


# --- CSV Helper & Chunking Functions ---

def get_val(row, keys):
    for k in keys:
        if k in row:
            return row[k]
        # Case-insensitive lookup
        for row_key in row.keys():
            if row_key.lower() == k.lower():
                return row[row_key]
    return None


def parse_list_field(val):
    if not val:
        return []
    val = val.strip()
    if val.startswith("[") and val.endswith("]"):
        try:
            parsed = json.loads(val)
            if isinstance(parsed, list):
                return [str(x).strip() for x in parsed]
        except Exception:
            pass
    # If the value contains space-separated tokens and no commas/semicolons, split by whitespace
    if " " in val and not ("," in val or ";" in val):
        return [x.strip() for x in val.split() if x.strip()]
    # Default to semicolon or comma delimiter
    delimiter = ";" if ";" in val else ","
    return [x.strip() for x in val.split(delimiter) if x.strip()]



def build_drug_id_map(docs_dir):
    id_map = {}
    if not os.path.exists(docs_dir):
        return id_map
    for filename in os.listdir(docs_dir):
        filepath = os.path.join(docs_dir, filename)
        if not os.path.isfile(filepath):
            continue
        name_lower = filename.lower()
        if name_lower.endswith(".csv") and ("medication" in name_lower or "drug" in name_lower):
            print(f"[Lookup] Scanning {filename} to build ID-to-name lookup...")
            try:
                with open(filepath, mode="r", encoding="utf-8-sig") as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        db_id = get_val(row, ["drugbank-id", "id"])
                        name = get_val(row, ["name", "drug_name", "drug", "title"])
                        if db_id and name:
                            id_map[db_id.strip()] = name.strip()
            except Exception as e:
                print(f"[Warning] Failed to parse {filename} for ID mapping: {e}")
    print(f"[Success] Loaded {len(id_map)} ID-to-name mappings.")
    return id_map


def chunk_csv_medication(row, id_map=None):
    chunks = []
    name = get_val(row, ["name", "drug_name", "drug", "title"])
    if not name:
        return chunks
    name = name.strip()

    indications = parse_list_field(get_val(row, ["indications", "indication", "uses"]))
    if indications:
        chunks.append({
            "text": f"{name} is used for {', '.join(indications)}.",
            "type": "medication",
            "name": name
        })

    # Fetch from "drug-interactions", "interactions", "interaction", "drug_interactions"
    interactions_val = get_val(row, ["drug-interactions", "interactions", "interaction", "drug_interactions"])
    interactions = parse_list_field(interactions_val)
    if interactions:
        resolved_interactions = []
        for item in interactions:
            item_clean = item.strip()
            if id_map and item_clean in id_map:
                resolved_interactions.append(id_map[item_clean])
            else:
                resolved_interactions.append(item_clean)
        
        # Split resolved interactions into smaller batches of 50 to avoid massive chunks
        batch_size = 50
        for idx in range(0, len(resolved_interactions), batch_size):
            batch = resolved_interactions[idx:idx + batch_size]
            chunks.append({
                "text": f"{name} interacts with {', '.join(batch)}.",
                "type": "medication",
                "name": name,
                "category": "interaction"
            })

    return chunks


def chunk_csv_disease(row):
    chunks = []
    name = get_val(row, ["name", "disease_name", "disease"])
    if not name:
        return chunks
    name = name.strip()

    symptoms = parse_list_field(get_val(row, ["symptoms", "symptom"]))
    treatment = parse_list_field(get_val(row, ["treatment", "treatments"]))
    notes = get_val(row, ["notes", "note", "description"]) or ""

    symptoms_str = f" presents with {', '.join(symptoms)}." if symptoms else ""
    treatment_str = f" Treatment includes {', '.join(treatment)}." if treatment else ""
    notes_str = f" {notes}" if notes else ""

    chunks.append({
        "text": f"{name}{symptoms_str}{treatment_str}{notes_str}".strip(),
        "type": "disease",
        "name": name
    })
    return chunks


def chunk_csv_rule(row):
    chunks = []
    text = get_val(row, ["text", "rule", "rule_text"])
    if not text:
        return chunks
    
    chunks.append({
        "text": text.strip(),
        "type": "rule",
        "category": get_val(row, ["category", "type"]) or "general"
    })
    return chunks


# --- Main Ingestion Function ---

def ingest():
    print("[Model] Loading embedding models (Dense & Sparse)...")
    dense_model = TextEmbedding("sentence-transformers/all-MiniLM-L6-v2")
    sparse_model = SparseTextEmbedding("Qdrant/bm25")

    print("[Docs] Scanning docs/ directory for JSON & CSV files...")
    base_dir = os.path.dirname(os.path.abspath(__file__))
    docs_dir = os.path.join(base_dir, "docs")
    
    id_map = build_drug_id_map(docs_dir)
    chunks = []
    if not os.path.exists(docs_dir):
        print(f"[Error] docs directory not found at {docs_dir}")
        return

    for filename in os.listdir(docs_dir):
        filepath = os.path.join(docs_dir, filename)
        if not os.path.isfile(filepath):
            continue
        
        name_lower = filename.lower()
        if name_lower.endswith(".json"):
            print(f"[JSON] Loading JSON file: {filename}")
            try:
                with open(filepath, encoding="utf-8") as f:
                    data = json.load(f)
                
                # Check for content type using file name
                if "medication" in name_lower or "drug" in name_lower:
                    for item in data:
                        chunks.extend(chunk_medication(item))
                elif "disease" in name_lower:
                    for item in data:
                        chunks.extend(chunk_disease(item))
                elif "rule" in name_lower:
                    for item in data:
                        chunks.extend(chunk_rule(item))
                else:
                    print(f"[Warning] Unknown JSON type for {filename}, skipping...")
            except Exception as e:
                print(f"[Error] Failed to parse JSON file {filename}: {e}")

        elif name_lower.endswith(".csv"):
            print(f"[CSV] Loading CSV file: {filename}")
            try:
                with open(filepath, mode="r", encoding="utf-8-sig") as f:
                    reader = csv.DictReader(f)
                    
                    if "medication" in name_lower or "drug" in name_lower:
                        for row in reader:
                            chunks.extend(chunk_csv_medication(row, id_map))
                    elif "disease" in name_lower:
                        for row in reader:
                            chunks.extend(chunk_csv_disease(row))
                    elif "rule" in name_lower:
                        for row in reader:
                            chunks.extend(chunk_csv_rule(row))
                    else:
                        print(f"[Warning] Unknown CSV type for {filename}, skipping...")
            except Exception as e:
                print(f"[Error] Failed to parse CSV file {filename}: {e}")

    print(f"[Info] Total chunks: {len(chunks)}")
    if not chunks:
        print("[Warning] No chunks found to ingest.")
        return

    start = time.time()
    batch_size = 100
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i:i + batch_size]
        texts = [c["text"] for c in batch]
        
        print(f"[Process] Encoding batch {i // batch_size + 1}/{(len(chunks) + batch_size - 1) // batch_size}...")
        dense_vectors = list(dense_model.embed(texts))
        sparse_vectors = list(sparse_model.embed(texts))
        
        points = []
        for chunk, dense_vec, sparse_vec in zip(batch, dense_vectors, sparse_vectors):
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
            
        print("[Qdrant] Uploading batch to Qdrant...")
        client.upsert(collection_name=COLLECTION_NAME, points=points)

    print(f"[Timer] Total embedding & ingestion time: {time.time() - start:.2f}s")
    print("[Success] Ingestion complete!")

if __name__ == "__main__":
    create_collection()
    ingest()