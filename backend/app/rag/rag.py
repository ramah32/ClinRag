from app.rag.retrieve import retrieve_chunks
from app.rag.filter import filter_chunks, build_context


def generate_context(symptoms, diagnosis, medications, patient_conditions=None, patient_meds=None):
    if patient_conditions is None:
        patient_conditions = []
    if patient_meds is None:
        patient_meds = []

    raw_chunks = retrieve_chunks(symptoms, diagnosis, medications, patient_conditions, patient_meds)

    filtered_chunks = filter_chunks(
        raw_chunks,
        diagnosis,
        medications,
        patient_conditions,
        patient_meds
    )

    context = build_context(filtered_chunks)

    return context