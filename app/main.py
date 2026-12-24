import time
import uuid

import structlog
from fastapi import FastAPI, Request

from app.api.v1.routers import api_router
from app.core.exceptions_handler import register_exception_handlers
from app.core.logger import setup_logging

setup_logging()
logger = structlog.get_logger()

app = FastAPI()

@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    structlog.contextvars.clear_contextvars()
    structlog.contextvars.bind_contextvars(request_id=request_id)

    start_time = time.perf_counter()
    response = await call_next(request)
    duration_ms = round((time.perf_counter() - start_time) * 1000, 2)

    logger.info(
        "http_request",
        method=request.method,
        path=request.url.path,
        status_code=response.status_code,
        duration_ms=duration_ms,
    )
    response.headers["X-Request-ID"] = request_id
    return response

app.include_router(api_router, prefix="/api/v1")
register_exception_handlers(app)
