import logging

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.responses import Response
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.exceptions import NotFoundError

logger = logging.getLogger(__name__)


def validation_exception_handler(request: Request, exc: Exception) -> Response:
    if not isinstance(exc, RequestValidationError):
        raise exc
    logger.debug(
        "Validation failed path=%s method=%s errors=%s",
        request.url.path,
        request.method,
        exc.errors(),
    )
    details = {}
    for err in exc.errors():
        loc = err.get("loc", ())
        key = loc[-1] if len(loc) > 1 else loc[0]
        if key != "body" and key not in details:
            details[str(key)] = err.get("msg", "Invalid value")
    return JSONResponse(
        status_code=422,
        content={"error": "Validation Failed", "details": details},
    )


def http_exception_handler(request: Request, exc: StarletteHTTPException) -> Response:
    """Catches any HTTPException (e.g. 404 from unknown routes or manual raises) and returns the consistent error shape."""
    logger.debug(
        "HTTP exception path=%s method=%s status_code=%s detail=%s",
        request.url.path,
        request.method,
        exc.status_code,
        exc.detail,
    )
    error_label = "Not Found" if exc.status_code == 404 else "Error"
    detail = exc.detail if isinstance(exc.detail, str) else str(exc.detail)
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": error_label, "details": {"message": detail}},
    )


def not_found_exception_handler(request: Request, exc: NotFoundError) -> Response:
    logger.debug(
        "Not found path=%s method=%s resource=%s identifier=%s",
        request.url.path,
        request.method,
        exc.resource,
        exc.identifier,
    )
    message = "Task not found" if exc.resource == "task" else f"{exc.resource} not found"
    return JSONResponse(
        status_code=404,
        content={"error": "Not Found", "details": {"message": message}},
    )
