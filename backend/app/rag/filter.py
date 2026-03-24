def extract_med_names(medications):
    """
    Extract medication names from strings like:
    'paracetamol 1000mg every 2 hours'
    """
    return [m.split()[0].lower() for m in medications]


def is_relevant(chunk, diagnosis, medications):
    """
    Determines whether a chunk is relevant to the case
    """
    text = chunk["text"].lower()
    med_names = extract_med_names(medications)

    # Match diagnosis
    if diagnosis and diagnosis.lower() in text:
        return True

    # Match medication names
    for med in med_names:
        if med in text:
            return True

    # Always allow rules
    return chunk["type"] == "rule"


def filter_chunks(chunks, diagnosis, medications, max_items=8):
    """
    Filters and prioritizes retrieved chunks
    """

    # Step 1: relevance filtering
    relevant = [
        c for c in chunks
        if is_relevant(c, diagnosis, medications)
    ]

    # Step 2: split by type
    rules = [c for c in chunks if c["type"] == "rule"]  # ALWAYS include rules
    meds = [c for c in relevant if c["type"] == "medication"]
    diseases = [c for c in relevant if c["type"] == "disease"]

    med_names = extract_med_names(medications)

    # Step 3: strongly match medication-related chunks
    relevant_meds = [
        m for m in meds
        if any(name in m["text"].lower() for name in med_names)
    ]

    # Step 4: PRIORITIZATION (VERY IMPORTANT)

    # 🔥 Highest priority: drug interactions
    interaction_meds = [
        m for m in relevant_meds
        if "interact" in m["text"].lower()
    ]

    # Next: dosage
    dosage_meds = [
        m for m in relevant_meds
        if "dosage" in m["text"].lower()
    ]

    # Remaining medication info
    other_meds = [
        m for m in relevant_meds
        if "dosage" not in m["text"].lower()
        and "interact" not in m["text"].lower()
    ]

    # Step 5: build final selection
    selected = []

    # Always include safety rules
    selected.extend(rules[:3])

    # 🔥 Add interaction info FIRST
    selected.extend(interaction_meds[:2])

    # Add dosage info
    selected.extend(dosage_meds[:2])

    # Add remaining medication info
    selected.extend(other_meds[:1])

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