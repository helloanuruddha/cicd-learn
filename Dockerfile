# Multi-stage build:
#   stage 1 "builder" has uv and installs the dependencies
#   stage 2 "runtime" copies only the result, so the final image is small and has no build tools.

# ---------- Stage 1: builder ----------
FROM python:3.14-slim AS builder

# Copy the uv binary from Astral's official image (pinned version = reproducible builds).
COPY --from=ghcr.io/astral-sh/uv:0.13.13 /uv /bin/uv

# UV_COMPILE_BYTECODE: pre-compile .py -> .pyc, so the container starts faster.
# UV_LINK_MODE=copy:   copy files into the venv instead of hard-linking (no warning inside Docker).
# UV_PYTHON_DOWNLOADS: never download Python; use the image's Python 3.14.
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=0

WORKDIR /app

# Copy ONLY the dependency files first. Docker caches each step (layer); as long as these
# two files don't change, the slow "install dependencies" step below is reused from cache,
# even when the app code changes.
COPY pyproject.toml uv.lock ./

# Install production dependencies into /app/.venv:
#   --locked  -> fail if uv.lock is out of date (same rule as CI)
#   --no-dev  -> skip pytest/ruff; they aren't needed to run the app
RUN uv sync --locked --no-dev

# Now copy the application code (this changes often, so it comes last).
COPY app ./app

# ---------- Stage 2: runtime ----------
FROM python:3.14-slim AS runtime

# Run as a normal user, not root: if the app is ever compromised, the attacker has less power.
RUN useradd --create-home --uid 1000 appuser

WORKDIR /app

# Take the virtualenv + code from the builder stage. uv itself is NOT copied.
COPY --from=builder --chown=appuser:appuser /app /app

# PATH: put the venv first, so "uvicorn" means /app/.venv/bin/uvicorn.
# PYTHONUNBUFFERED: print logs immediately (important for Cloud Logging later).
# PORT: Cloud Run tells the container which port to listen on via $PORT (default 8080).
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PORT=8080

USER appuser

# Documentation only: says which port the app listens on.
EXPOSE 8080

# Start the web server. "sh -c" is needed so ${PORT} gets expanded; "exec" makes uvicorn
# the main process (PID 1), so it receives the stop signal when Cloud Run shuts it down.
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT}"]
