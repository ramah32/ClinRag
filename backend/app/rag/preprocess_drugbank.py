import os
import csv
import json
import time

def get_val(row, keys):
    for k in keys:
        if k in row:
            return row[k]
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
    if " " in val and not ("," in val or ";" in val):
        return [x.strip() for x in val.split() if x.strip()]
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

def main():
    print("[Preprocess] Starting DrugBank CSV pre-processing...")
    start_time = time.time()
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    docs_dir = os.path.join(base_dir, "docs")
    
    id_map = build_drug_id_map(docs_dir)
    chunks = []
    
    csv_file = os.path.join(docs_dir, "drugbank_clean.csv")
    if not os.path.exists(csv_file):
        print(f"[Error] drugbank_clean.csv not found at {csv_file}")
        return
        
    print(f"[Preprocess] Loading and chunking {csv_file}...")
    try:
        with open(csv_file, mode="r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                chunks.extend(chunk_csv_medication(row, id_map))
    except Exception as e:
        print(f"[Error] Failed to parse CSV: {e}")
        return
        
    print(f"[Preprocess] Generated {len(chunks)} chunks.")
    
    output_file = os.path.join(docs_dir, "drugbank_processed.json")
    print(f"[Preprocess] Saving chunks to {output_file}...")
    try:
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(chunks, f, indent=2, ensure_ascii=False)
        print(f"[Success] Preprocessing complete! Time taken: {time.time() - start_time:.2f}s")
    except Exception as e:
        print(f"[Error] Failed to write JSON output: {e}")

if __name__ == "__main__":
    main()
