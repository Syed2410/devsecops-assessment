import json
import logging
import os
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI
from pydantic import BaseModel
from prometheus_client import Counter, Histogram, make_asgi_app

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger("worker-service")

JOBS_PROCESSED = Counter(
    "worker_jobs_processed_total",
    "Total number of jobs processed"
)
JOB_DURATION = Histogram(
    "worker_job_duration_seconds",
    "Job processing duration"
)

ready = False


@asynccontextmanager
async def lifespan(app: FastAPI):
    global ready
    ready = True
    logger.info(json.dumps({
        "event": "worker_started",
        "service": "worker-service"
    }))
    yield
    ready = False
    logger.info(json.dumps({
        "event": "worker_stopped",
        "service": "worker-service"
    }))


app = FastAPI(
    title="DevSecOps Worker Service",
    docs_url=None,
    redoc_url=None,
    lifespan=lifespan
)

app.mount("/metrics", make_asgi_app())


class Job(BaseModel):
    job_id: str
    task: str


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/ready")
def readiness():
    return {"status": "ready" if ready else "not_ready"}


@app.post("/api/v1/jobs/process")
def process_job(job: Job):
    start = time.time()

    logger.info(json.dumps({
        "event": "job_received",
        "job_id": job.job_id,
        "task": job.task
    }))

    # Demo processing; message-queue integration can be added separately.
    duration = time.time() - start
    JOB_DURATION.observe(duration)
    JOBS_PROCESSED.inc()

    logger.info(json.dumps({
        "event": "job_processed",
        "job_id": job.job_id,
        "duration_seconds": duration
    }))

    return {
        "job_id": job.job_id,
        "status": "processed"
    }
