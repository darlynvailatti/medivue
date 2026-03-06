import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException

from app.api.exceptions import (
    http_exception_handler,
    not_found_exception_handler,
    validation_exception_handler,
)
from app.api.routers import tasks
from app.core.config import Settings
from app.core.database import engine
from app.core.exceptions import NotFoundError
from app.core.models import Base

settings = Settings()

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.debug("Creating database tables")
    Base.metadata.create_all(bind=engine)
    yield
    logger.debug("Lifespan shutdown")


app = FastAPI(
    title="MediVue Task Management API",
    description="REST API for managing tasks with filtering, tagging, and deadlines. Use the endpoints below to create, list, get, update, and soft-delete tasks.",
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(NotFoundError, not_found_exception_handler)
app.include_router(tasks.router)


@app.get("/")
def root():
    return {"message": "MediVue Task Management API"}
