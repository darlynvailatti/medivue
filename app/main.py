from fastapi import FastAPI

from app.config import Settings

settings = Settings()

app = FastAPI(
    title="MediVue Task Management API",
    description="Task Management API with filtering, tagging, and deadlines",
    version="0.1.0",
)


@app.get("/")
def root():
    return {"message": "MediVue Task Management API"}
