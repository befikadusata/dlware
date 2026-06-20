from fastapi import Request
from fastapi import HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

class ProblemDetail(Exception):
    def __init__(self, status: int, title: str, detail: str, type_uri: str, extensions: dict = None):
        self.status = status
        self.title = title
        self.detail = detail
        self.type_uri = type_uri
        self.extensions = extensions or {}

async def problem_detail_handler(request: Request, exc: ProblemDetail):
    return JSONResponse(
        status_code=exc.status,
        content={
            "type": f"https://ebridge.local/errors/{exc.type_uri}",
            "title": exc.title,
            "status": exc.status,
            "detail": exc.detail,
            "instance": request.url.path,
            **({"extensions": exc.extensions} if exc.extensions else {})
        }
    )

async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = []
    for error in exc.errors():
        field = ".".join(str(loc) for loc in error["loc"])
        errors.append({"field": field, "message": error["msg"]})
    return JSONResponse(
        status_code=400,
        content={
            "type": "https://ebridge.local/errors/validation",
            "title": "Validation Error",
            "status": 400,
            "detail": "Request validation failed",
            "instance": request.url.path,
            "extensions": {"errors": errors}
        }
    )


async def http_exception_handler(request: Request, exc: HTTPException):
    detail = exc.detail if isinstance(exc.detail, str) else "Request failed"
    title = "Unauthorized" if exc.status_code == 401 else "Forbidden" if exc.status_code == 403 else "Request Error"
    type_uri = "unauthorized" if exc.status_code == 401 else "forbidden" if exc.status_code == 403 else "http-error"
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "type": f"https://ebridge.local/errors/{type_uri}",
            "title": title,
            "status": exc.status_code,
            "detail": detail,
            "instance": request.url.path,
        },
    )

def raise_problem(status: int, type_uri: str, title: str, detail: str, extensions: dict = None):
    raise ProblemDetail(status, title, detail, type_uri, extensions)
