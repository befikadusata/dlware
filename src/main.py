import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException
from fastapi.exceptions import RequestValidationError

from src.config import settings
from src.interfaces.http.error_handler import (
    ProblemDetail,
    http_exception_handler,
    problem_detail_handler,
    validation_exception_handler,
)
from src.infrastructure.database import Base, engine
from src.interfaces.http.routers.invoices import router as invoices_router
from src.interfaces.http.routers.system import router as system_router
from src.interfaces.http.routers.tenants import router as tenants_router
from src.infrastructure.logging_config import configure_logging, get_logger, set_correlation_id
from src.interfaces.http.validation import validate_invoice_request

configure_logging()
logger = get_logger()

@asynccontextmanager
async def lifespan(app: FastAPI):
    if settings.AUTO_CREATE_SCHEMA:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.warning("AUTO_CREATE_SCHEMA enabled; using create_all for startup")
    else:
        logger.info("AUTO_CREATE_SCHEMA disabled; expecting schema via Alembic migrations")
    logger.info("Dlware started")
    yield

app = FastAPI(
    title=settings.APP_NAME,
    description="EIMS Integration Middleware",
    version="1.0.0",
    lifespan=lifespan,
)


@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    set_correlation_id(request_id)
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response


@app.middleware("http")
async def invoice_validation_middleware(request: Request, call_next):
    return await validate_invoice_request(request, call_next)


@app.exception_handler(ProblemDetail)
async def problem_handler(request: Request, exc: ProblemDetail):
    return await problem_detail_handler(request, exc)


@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    return await validation_exception_handler(request, exc)


@app.exception_handler(HTTPException)
async def http_handler(request: Request, exc: HTTPException):
    return await http_exception_handler(request, exc)


app.include_router(invoices_router)
app.include_router(tenants_router)
app.include_router(system_router)
