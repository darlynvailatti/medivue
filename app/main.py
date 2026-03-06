from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from app.config import Settings
from app.exceptions import exception_handler
from app.routers import tasks

settings = Settings()

app = FastAPI(
    title="MediVue Task Management API",
    description="Task Management API with filtering, tagging, and deadlines",
    version="0.1.0",
)

app.add_exception_handler(RequestValidationError, exception_handler)
app.include_router(tasks.router)
