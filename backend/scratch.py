from app.rag.rag import generate_context

symptoms = ["fever", "cough"]
diagnosis = "flu"
medications = ["paracetamol 500mg"]

context = generate_context(symptoms, diagnosis, medications)
print("--- CONTEXT ---")
print(context)
