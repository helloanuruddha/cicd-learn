import logging
import os

from fastapi import FastAPI

from app.logging_config import setup_logging

# APP_VERSION is injected at deploy time (the git commit SHA), so hitting "/"
# tells you exactly which commit is live on Cloud Run.
APP_VERSION = os.getenv("APP_VERSION", "local")

setup_logging(os.getenv("LOG_LEVEL", "INFO"))
logger = logging.getLogger("cicd_learn")

app = FastAPI(title="cicd-learn", version=APP_VERSION)

logger.info("app starting", extra={"fields": {"version": APP_VERSION}})


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Hello from cicd-learn!", "version": APP_VERSION}


@app.get("/health")
def health() -> dict[str, str]:
    """Used by the deploy pipeline's smoke test and the uptime check."""
    return {"status": "ok"}


@app.get("/add")
def add(a: int, b: int) -> dict[str, int]:
    """Trivial business logic so we have something meaningful to unit-test."""
    result = a + b
    # A structured application log: each key becomes a filterable field in Cloud Logging.
    logger.info(
        "added numbers", extra={"fields": {"endpoint": "/add", "a": a, "b": b, "result": result}}
    )
    return {"result": result}


@app.get("/error")
def error() -> None:
    """Deliberately fails with HTTP 500, to test logging, Error Reporting and alerts.

    The exception is not caught, so FastAPI returns "500 Internal Server Error" and
    uvicorn logs the stack trace at ERROR severity.
    """
    raise RuntimeError("Deliberate test error from /error")
