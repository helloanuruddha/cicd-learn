import os

from fastapi import FastAPI

# APP_VERSION is injected at deploy time (the git commit SHA), so hitting "/"
# tells you exactly which commit is live on Cloud Run.
APP_VERSION = os.getenv("APP_VERSION", "local")

app = FastAPI(title="cicd-learn", version=APP_VERSION)


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Hello from cicd-learn!", "version": APP_VERSION}


@app.get("/health")
def health() -> dict[str, str]:
    """Used by the deploy pipeline's smoke test."""
    return {"status": "ok"}


@app.get("/add")
def add(a: int, b: int) -> dict[str, int]:
    """Trivial business logic so we have something meaningful to unit-test."""
    return {"result": a + b}
