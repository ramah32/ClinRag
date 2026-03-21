def format_clinical_case(patient, symptoms, diagnosis, proposed_medications):
    """
    Transforms patient data + doctor input into LLM-ready prompt text.
    """

    # Symptoms (doctor input)
    symptoms_text = (
        "\n".join(f"- {s}" for s in symptoms)
        if symptoms else "- None provided"
    )

    # Medical History (Conditions)
    conditions_text = (
        "\n".join(
            f"- {c.name}" +
            (f" (diagnosed: {c.diagnosed_at.date()})" if c.diagnosed_at else "") +
            (f" | Notes: {c.notes}" if c.notes else "")
            for c in patient.conditions
        )
        if patient.conditions else "- None"
    )

    # Current Medications
    current_meds_text = (
        "\n".join(
            f"- {m.name}" +
            (f" | Dosage: {m.dosage}" if m.dosage else "") +
            (f" | Frequency: {m.frequency}" if m.frequency else "") +
            (f" | Notes: {m.notes}" if m.notes else "")
            for m in patient.medications
        )
        if patient.medications else "- None"
    )

    # Proposed medications (doctor input)
    proposed_meds_text = (
        "\n".join(f"- {m}" for m in proposed_medications)
        if proposed_medications else "- None"
    )

    diagnosis_text = diagnosis if diagnosis else "Not provided"

    return f"""
You are a clinical decision support AI.

Your task is to evaluate the doctor's assessment of a patient.

Instructions:
- Assess whether the diagnosis is consistent with the symptoms
- Suggest possible alternative diagnoses if relevant
- Identify any risks or issues in the proposed treatment
- Recommend improvements or next steps
- Be critical and do not assume the doctor's diagnosis is correct

----------------------------

Patient Profile:
- Age: {patient.age}
- Gender: {patient.gender.upper()}

Medical History:
{conditions_text}

Current Medications:
{current_meds_text}

----------------------------

Current Visit:

Symptoms:
{symptoms_text}

Doctor's Preliminary Diagnosis:
- {diagnosis_text}

Proposed Treatment:
{proposed_meds_text}

----------------------------

Provide your response in this format:

1. Assessment of Diagnosis
2. Possible Alternative Diagnoses
3. Treatment Evaluation
4. Recommendations
"""