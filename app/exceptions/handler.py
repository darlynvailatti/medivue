from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.responses import Response


def exception_handler(request: Request, exc: Exception) -> Response:
    if not isinstance(exc, RequestValidationError):
        raise exc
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
