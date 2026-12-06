# cicd-learn: Plan

Goal: learn a full CI/CD pipeline end to end:
**GitHub Actions → Artifact Registry → Cloud Run**, plus monitoring on Google Cloud.

## Phase 1: App, tests and lint ✅

- Small FastAPI app (`app/main.py`) with `/`, `/health` and `/add`.
- `/` returns `APP_VERSION`, set to the git commit SHA at deploy time, so you can see which commit is live.
- pytest tests (`tests/`) and ruff linting, all managed with uv (`uv.lock` committed).

## Phase 2: CI with GitHub Actions ✅

- `.github/workflows/ci.yml` runs on every PR and on pushes to `main`:
  install uv → `uv sync --locked` → `ruff check` → `ruff format --check` → `pytest`.
- Branch protection on `main`: a PR can only merge when CI passes.
- Exercise: open a PR with a deliberately failing test and watch CI block it.

## Phase 3: Docker ✅

- Multi-stage `Dockerfile`: the first stage installs dependencies with uv, the second runs on
  `python:3.14-slim` as a non-root user and listens on `$PORT` (the port Cloud Run provides).
- `.dockerignore`; check locally with `docker build` and `docker run`.
- Add a `docker build` step to CI.

## Phase 4: Google Cloud setup (once) ✅

- Create a project, link billing, and enable the Cloud Run, Artifact Registry, IAM Credentials
  and Cloud Build APIs.
- Create an Artifact Registry Docker repository to store the images.
- Create a deploy service account with the minimum roles: Run Admin, Artifact Registry Writer,
  Service Account User.
- Set up Workload Identity Federation so GitHub Actions logs in to Google Cloud without a JSON
  key. Limit it to this repo.
- Save the project ID, region and so on as GitHub repository variables.
- Optional: put the setup in `infra/setup.sh`, later move it to Terraform.

What was actually created (done by hand in the Console):

| Resource | Name |
|---|---|
| Region | `asia-south1` |
| Artifact Registry repo | `cicd-learn` (Docker) |
| Deployer SA (used by GitHub Actions) | `id-github-deployer@…`: Run Admin (project), AR Writer (repo only), Service Account User (on runtime SA only) |
| Runtime SA (the app runs as this) | `cicd-learn-run@…`: no roles |
| WIF pool / provider | `github` / `cicd-learn-repo`, condition `assertion.repository=='helloanuruddha/cicd-learn'` |
| GitHub variables | `GCP_PROJECT_ID`, `GCP_REGION`, `GCP_WIF_PROVIDER`, `GCP_DEPLOY_SA`, `GCP_RUNTIME_SA`, `GCP_AR_REPO` |
| Budget alert | set in Billing |

## Phase 5: CD, deploying to Cloud Run ✅

- `.github/workflows/deploy.yml` runs on every push to `main`:
  1. log in to Google Cloud through Workload Identity Federation
  2. build the image and tag it with the commit SHA
  3. push it to Artifact Registry
  4. `gcloud run deploy` with `APP_VERSION=<sha>`
- Smoke test: call `/health` and confirm `/` reports the new version.

## Phase 6: Monitoring

- Structured JSON logs, so Cloud Logging parses the log level and request details.
- Cloud Monitoring uptime check on `/health`, with an email alert.
- Alerts on error rate and p95 latency (Cloud Run records these already). Test them with a
  deliberately failing `/error` endpoint.
- Optional: OpenTelemetry tracing sent to Cloud Trace.

## Phase 7: Extras

- Separate staging and production environments, with manual approval before production.
- Gradual rollouts (send a small share of traffic to the new version first) and rollback by
  moving traffic back.
- Dependabot for dependency updates, and image vulnerability scanning.
