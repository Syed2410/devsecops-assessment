import json
import logging
import os
import secrets
from contextlib import asynccontextmanager

from fastapi import FastAPI, Header, HTTPException
from prometheus_client import Counter, make_asgi_app

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger("auth-service")

AUTH_REQUESTS = Counter(
    "auth_requests_total",
    "Total authentication requests",
    ["result"]
)

ready = False


@asynccontextmanager
async def lifespan(app: FastAPI):
    global ready
    ready = True
    logger.info(json.dumps({
        "event": "auth_service_started",
        "service": "auth-service"
    }))
    yield
    ready = False


app = FastAPI(
    title="DevSecOps Auth Service",
    docs_url=None,
    redoc_url=None,
    lifespan=lifespan
)

app.mount("/metrics", make_asgi_app())


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/ready")
def readiness():
    return {"status": "ready" if ready else "not_ready"}


@app.get("/api/v1/verify")
def verify_token(x_api_key: str | None = Header(default=None)):
    expected_key = os.getenv("AUTH_API_KEY")

    if not expected_key:
        AUTH_REQUESTS.labels(result="error").inc()
        raise HTTPException(status_code=503, detail="Authentication service not configured")

    if not x_api_key or not secrets.compare_digest(x_api_key, expected_key):
        AUTH_REQUESTS.labels(result="denied").inc()
        logger.warning(json.dumps({"event": "authentication_denied"}))
        raise HTTPException(status_code=401, detail="Invalid credentials")

    AUTH_REQUESTS.labels(result="allowed").inc()
    logger.info(json.dumps({"event": "authentication_allowed"}))
    return {"authenticated": True}
