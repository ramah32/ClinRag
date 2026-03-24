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
    tasks = []
    response_format = []
    
    if has_symptoms and has_diagnosis:
        tasks.append("1. Assessment of Diagnosis: Use symptoms to verify the doctor's diagnosis.")
        response_format.append("1. Assessment of Diagnosis\n- [Point]\n  Evidence: \"...\"")
    
    if has_symptoms:
        tasks.append("2. Possible Alternative Diagnoses: Suggest only if symptoms explicitly match alternatives in Knowledge.")
        response_format.append("2. Possible Alternative Diagnoses\n- [Point]\n  Evidence: \"...\"")

    # Standard sections including the Safety Override instruction
    tasks.extend([
        "3. Treatment Evaluation: Assess if the drug matches the diagnosis in the Knowledge Base.",
        "4. Risks / Contraindications: Identify drug-drug interactions or allergy risks.",
        "5. Recommendations: Provide specific actions based on the above."
    ])
    
    response_format.extend([
        "3. Treatment Evaluation\n- [Point]\n  Evidence: \"...\"",
        "4. Risks / Contraindications\n- [Point]\n  Evidence: \"...\"",
        "5. Recommendations\n- [Point]\n  Evidence: \"...\"",
        "6. Confidence Level (Low / Medium / High)"
    ])

    # 3. Final Prompt Assembly
    return f"""
You are a STRICT clinical decision support AI. 

### CRITICAL HIERARCHY:
1. **SAFETY OVERRIDES INDICATION:** If a medication is indicated for a diagnosis but is flagged as UNSAFE (due to drug-drug interactions, allergies, or patient history), you MUST recommend AGAINST it. 
2. **SAFETY FIRST:** A treatment that is "correct" for a disease but "unsafe" for the patient is an INCORRECT treatment.

### CONSTRAINTS:
- Use ONLY the "Retrieved Medical Knowledge" provided below.
- If a claim is not explicitly stated in the knowledge, omit it entirely.
- Format every point with an 'Evidence: "..."' line containing a direct quote.
- Do NOT include "No supporting evidence" strings.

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
### YOUR TASKS:
{chr(10).join(tasks)}

---
### RESPONSE FORMAT (STRICT):
{chr(10).join(response_format)}
"""