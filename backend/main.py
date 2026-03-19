from fastapi import FastAPI
from database import engine

app = FastAPI()

@app.get("/")
def root():
    try:
        connection = engine.connect()
        connection.close()
        return {"message": "DB Connected Successfully ✅"}
    except Exception as e:
        return {"error": str(e)}