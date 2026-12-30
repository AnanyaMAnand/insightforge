# InsightForge

InsightForge analyzes datasets you upload, profiles and cleans records, discovers business metrics, detects anomalies, ranks dimensional contributors, and produces downloadable reports. Analysis and chat answers are calculated from the selected dataset; bundled `sample_*` files are not loaded into the workspace by default.

## Run with Docker

Copy `.env.example` to `.env`, replace both database and Redis passwords with
different long random alphanumeric values, then start Docker Desktop and run:

```powershell
docker compose up --build
```

The UI is available at `http://localhost:5173`. The API is reverse-proxied by
the frontend container at `/api/v1/`; PostgreSQL and the backend are not
published to the host. See [docs/api.md](docs/api.md) and
[docs/deployment.md](docs/deployment.md).

For a domain-backed VPS deployment with automatic HTTPS, use the optional
`docker-compose.caddy.yml` override described in [docs/deployment.md](docs/deployment.md).

## Local development

Use a 64-bit Python 3.11+ environment for the backend. Install
`backend/requirements.txt`, copy `backend/.env.example` to `backend/.env`, run
`alembic upgrade head` and `uvicorn app.main:app --reload` from `backend`, then
run `npm install; npm run dev` from `frontend`. Local analysis runs synchronously
by default; Compose uses a Redis/Celery worker.

Configure optional LLM and SMTP settings in `.env` as needed. Start by creating
an account and uploading your own CSV, TSV, Excel, or JSON file. The API requires
authentication and scopes data to the account that uploaded it.

To retain access to existing ownerless datasets after updating, first verify
which account is authorized to receive them, then run from `backend`:

```powershell
python -m scripts.claim_legacy_datasets --owner-email owner@example.com --confirm
```

## Project layout

- `backend/` — FastAPI application, deterministic analytics, agents, database models, and tests
- `frontend/` — React and TypeScript dashboard
- `data/` — optional sample files for local experiments; not auto-loaded
- `docs/` — architecture, API, methodology, and UI documentation
- `storage/` — runtime uploads and generated reports
- `tools/` — workspace validation and maintenance scripts

Generated environments, dependency folders, caches, databases, uploads, reports,
and build output are excluded through the root `.gitignore`.
