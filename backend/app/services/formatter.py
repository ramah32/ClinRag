def format_clinical_case(patient, symptoms, diagnosis, proposed_medications, context):
    """
    Refactored with Safety Override Logic:
    Ensures safety risks (interactions/history) take precedence over treatment indications.
    """
    
    # 1. Data Processing
    has_symptoms = bool(symptoms and any(symptoms))
    has_diagnosis = bool(diagnosis)
    
    # Pre-formatting strings
    symptoms_text = "\n".join(f"- {s}" for s in symptoms if s) if has_symptoms else "- None provided"
    
    conditions_text = (
        "\n".join(
            f"- {c.name}" +
            (f" (diagnosed: {c.diagnosed_at.date()})" if c.diagnosed_at else "") +
            (f" | Notes: {c.notes}" if c.notes else "")
            for c in patient.conditions
        ) if patient.conditions else "- None"
    )

    current_meds_text = (
        "\n".join(f"- {m.name} | Dosage: {m.dosage} | Freq: {m.frequency}" for m in patient.medications)
        if patient.medications else "- None"
    )

    proposed_meds_text = (
        "\n".join(f"- {m}" for m in proposed_medications)
        if proposed_medications else "- None"
    )

    # 2. Dynamic Task Construction
    response_format = []
    
    if has_symptoms and has_diagnosis:
        response_format.append("**Diagnosis Assessment**: [Aligned/Not Aligned/Unclear]\n- [1-sentence reasoning]\n- Evidence: \"...\"")
    
    if has_symptoms:
        response_format.append("**Alternative Diagnoses**: [List or None]\n- [1-sentence reasoning]\n- Evidence: \"...\"")

    response_format.extend([
        "**Treatment Evaluation**: [Appropriate/Inappropriate]\n- [1-sentence reasoning]\n- Evidence: \"...\"",
        "**Safety & Risks**: [List risks or None]\n- [1-sentence reasoning]\n- Evidence: \"...\"",
        "**Final Recommendation**: [1-sentence actionable recommendation]\n- Evidence: \"...\"",
        "**Confidence Level**: [Low/Medium/High]"
    ])

    # 3. Final Prompt Assembly
    return f"""
You are an ultra-concise, STRICT clinical decision support AI. 

### ZERO HALLUCINATION POLICY:
- Rely EXCLUSIVELY on the "Retrieved Medical Knowledge". DO NOT use outside knowledge.
- If information is missing from the retrieved knowledge, you MUST output "Data not found in retrieved medical knowledge."
- Direct quotes ("...") MUST be exact matches from the retrieved knowledge.
- Where you are asked for evidence, ONLY give evidence that is directly relevant to the recommendation you are making.

### CRITICAL SAFETY OVERRIDE:
- If a treatment is indicated for a diagnosis but UNSAFE for the patient (interactions/allergies), you MUST recommend strongly AGAINST it.

### RETRIEVED MEDICAL KNOWLEDGE:
{context}

---

### PATIENT CASE:
- Age/Gender: {patient.age} / {patient.gender.upper()}
- Medical History: {conditions_text}
- Current Meds: {current_meds_text}
- Current Symptoms: {symptoms_text}
- Preliminary Diagnosis: {diagnosis if diagnosis else "None"}
- Proposed Treatment: {proposed_meds_text}

---

### REQUIRED RESPONSE FORMAT:
{chr(10).join(response_format)}
"""