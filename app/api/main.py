from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from app.api.exceptions import exception_handler
from app.api.routers import tasks
from app.core.config import Settings

settings = Settings()

app = FastAPI(
    title="MediVue Task Management API",
    description="Task Management API with filtering, tagging, and deadlines",
    version="0.1.0",
)

app.add_exception_handler(RequestValidationError, exception_handler)
app.include_router(tasks.router)


@app.get("/")
def root():
    return {"message": "MediVue Task Management API"}
