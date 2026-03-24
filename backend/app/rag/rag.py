from app.rag.retrieve import retrieve_chunks
from app.rag.filter import filter_chunks, build_context


def generate_context(symptoms, diagnosis, medications):
    raw_chunks = retrieve_chunks(symptoms, diagnosis, medications)

    filtered_chunks = filter_chunks(
        raw_chunks,
        diagnosis,
        medications
    )

    context = build_context(filtered_chunks)

    return context