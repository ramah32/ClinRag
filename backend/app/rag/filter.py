def extract_med_names(medications):
    """
    Extract medication names from strings like:
    'paracetamol 1000mg every 2 hours'
    """
    return [m.split()[0].lower() for m in medications]


def is_relevant(chunk, diagnosis, medications, patient_conditions=None, patient_meds=None):
    """
    Determines whether a chunk is relevant to the case
    """
    if patient_conditions is None:
        patient_conditions = []
    if patient_meds is None:
        patient_meds = []

    text = chunk.get("text", "").lower()
    med_names = extract_med_names(medications)
    p_med_names = extract_med_names(patient_meds)
    all_med_names = list(set(med_names + p_med_names))

    # For rules, only include if they mention any case-related medications, conditions, or diagnosis
    if chunk.get("type") == "rule":
        for med in all_med_names:
            if med in text:
                return True
        if diagnosis and diagnosis.lower() in text:
            return True
        for cond in patient_conditions:
            if cond and cond.lower() in text:
                return True
        return False

    # Payload-based matching for medication
    chunk_name = chunk.get("name", "").lower()
    if chunk_name and any(name == chunk_name for name in all_med_names):
        return True

    # Match diagnosis
    if diagnosis and diagnosis.lower() in text:
        return True

    # Match patient conditions (medical history)
    for cond in patient_conditions:
        if cond and cond.lower() in text:
            return True

    # Match medication names
    for med in all_med_names:
        if med in text:
            return True

    return False


def filter_chunks(chunks, diagnosis, medications, patient_conditions=None, patient_meds=None, max_items=8):
    """
    Filters and prioritizes retrieved chunks using pre-sorted vector scores and payload properties
    """
    if patient_conditions is None:
        patient_conditions = []
    if patient_meds is None:
        patient_meds = []

    # Step 1: relevance filtering
    relevant = [
        c for c in chunks
        if is_relevant(c, diagnosis, medications, patient_conditions, patient_meds)
    ]

    # Step 2: split by type using strict payload matching
    rules = [c for c in relevant if c.get("type") == "rule"]  # Only include relevant rules
    meds = [c for c in relevant if c.get("type") == "medication"]
    diseases = [c for c in relevant if c.get("type") == "disease"]

    # Step 3: prioritize medication-related chunks using explicit metadata and text patterns
    interaction_meds = [m for m in meds if m.get("category") == "interaction"]
    dosage_meds = [m for m in meds if "group" in m]
    contraindication_meds = [
        m for m in meds
        if m.get("category") == "contraindication"
        or "should not be used" in m.get("text", "").lower()
        or "contraindicated" in m.get("text", "").lower()
    ]
    other_meds = [
        m for m in meds
        if m not in interaction_meds
        and m not in dosage_meds
        and m not in contraindication_meds
    ]

    # Step 5: build final selection
    selected = []

    # Always include safety rules
    selected.extend(rules[:3])

    # 🔥 Add contraindications and interactions FIRST
    selected.extend(contraindication_meds[:2])
    selected.extend(interaction_meds[:2])

    # Add dosage info
    selected.extend(dosage_meds[:2])

    # Add remaining medication info
    selected.extend(other_meds[:2])

    # Add disease context
    selected.extend(diseases[:2])

    # Limit total
    return selected[:max_items]


def build_context(filtered_chunks):
    """
    Converts filtered chunks into structured prompt context
    """

    if not filtered_chunks:
        return "No highly relevant medical knowledge retrieved."

    context = []

    rules = [c for c in filtered_chunks if c["type"] == "rule"]
    meds = [c for c in filtered_chunks if c["type"] == "medication"]
    diseases = [c for c in filtered_chunks if c["type"] == "disease"]

    if rules:
        context.append("[Safety Rules]")
        context.extend(f"- {r['text']}" for r in rules)

    if meds:
        context.append("\n[Medications]")
        context.extend(f"- {m['text']}" for m in meds)

    if diseases:
        context.append("\n[Diseases]")
        context.extend(f"- {d['text']}" for d in diseases)

    return "\n".join(context)