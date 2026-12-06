# cicd-learn

A tiny FastAPI app used to practise a CI/CD pipeline: **GitHub Actions → Artifact Registry → Cloud Run**.

**Live:** https://cicd-learn-eqi6737wsq-el.a.run.app ([API docs](https://cicd-learn-eqi6737wsq-el.a.run.app/docs)).
Every merge to `main` is tested and deployed automatically.

## Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/` | Hello message plus the deployed version (git SHA) |
| GET | `/health` | Health check used by the deploy smoke test |
| GET | `/add?a=1&b=2` | Adds two integers |
| GET | `/error` | Always fails with HTTP 500; used to test logging and alerts |

## Local development (uv)

```bash
uv sync                                  # create .venv from uv.lock
uv run uvicorn app.main:app --reload     # http://localhost:8000/docs
uv run pytest                            # tests
uv run ruff check .                      # lint
uv run ruff format .                     # format
```

## Roadmap

- [x] Phase 1: App, tests and lint
- [x] Phase 2: CI workflow (lint + test on PRs, branch protection)
- [x] Phase 3: Dockerfile (built in CI)
- [x] Phase 4: GCP setup (Artifact Registry, Workload Identity Federation)
- [x] Phase 5: CD workflow (deploy to Cloud Run on push to `main`)
- [ ] Phase 6: Monitoring (structured logs, uptime check, alerts)
- [ ] Phase 7: Extras (staging/prod environments, approvals, rollback)
