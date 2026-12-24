
import json
import logging
import os
import sys
from datetime import datetime, timezone
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response, HTTPException, Depends
from fastapi.security import APIKeyHeader
from starlette.status import HTTP_401_UNAUTHORIZED
import secrets
from prometheus_client import (
    Counter,
    Histogram,
    generate_latest,
    CONTENT_TYPE_LATEST,
)

class JsonFormatter(logging.Formatter):
    def format(self, record):
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "service": "api-service",
            "message": record.getMessage(),
        }
        return json.dumps(log_entry)


handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(JsonFormatter())

logger = logging.getLogger("api-service")
logger.setLevel(logging.INFO)
logger.handlers.clear()
logger.addHandler(handler)
logger.propagate = False

REQUEST_COUNT = Counter(
    "api_requests_total",
    "Total number of API requests",
    ["method", "endpoint", "status"],
)

REQUEST_LATENCY = Histogram(
    "api_request_duration_seconds",
    "API request duration in seconds",
    ["method", "endpoint"],
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("API service starting")
    yield
    logger.info("API service shutting down")


app = FastAPI(
    title="DevSecOps API Service",
    version="1.0.0",
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None,
)

API_KEY_NAME = "X-API-Key"

api_key_header = APIKeyHeader(
    name=API_KEY_NAME,
    auto_error=False,
)


async def verify_api_key(api_key: str = Depends(api_key_header)):
    expected_api_key = os.getenv("API_KEY")

    if not expected_api_key:
        raise HTTPException(
            status_code=500,
            detail="API authentication is not configured",
        )

    if not api_key or not secrets.compare_digest(
        api_key, expected_api_key
    ):
        raise HTTPException(
            status_code=HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key",
        )

    return True


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    import time

    start_time = time.perf_counter()

    response = await call_next(request)

    duration = time.perf_counter() - start_time
    endpoint = request.url.path

    if endpoint != "/metrics":
        REQUEST_COUNT.labels(
            request.method, endpoint, str(response.status_code)
        ).inc()

        REQUEST_LATENCY.labels(
            request.method, endpoint
        ).observe(duration)

    return response


@app.get("/")
async def root():
    logger.info("Root endpoint accessed")
    return {"service": "api-service", "status": "running"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.get("/ready")
async def readiness():
    return {"status": "ready"}


@app.get("/api/v1/info")
async def service_info(
    authenticated: bool = Depends(verify_api_key),
):
    return {
        "service": "api-service",
        "version": "1.0.0",
        "environment": os.getenv("APP_ENV", "development"),
    }


@app.get("/metrics", include_in_schema=False)
async def metrics():
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST,
    )
