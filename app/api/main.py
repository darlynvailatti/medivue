from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from app.api.exceptions import exception_handler
from app.api.routers import tasks
from app.core.config import Settings
from app.core.database import engine
from app.core.models import Base

settings = Settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="MediVue Task Management API",
    description="REST API for managing tasks with filtering, tagging, and deadlines. Use the endpoints below to create, list, get, update, and soft-delete tasks.",
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.add_exception_handler(RequestValidationError, exception_handler)
app.include_router(tasks.router)


@app.get("/")
def root():
    return {"message": "MediVue Task Management API"}
