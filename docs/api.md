# API

## Versioning

The canonical API is versioned under `/api/v1`. The previous `/api` endpoints
remain available as compatibility aliases and are omitted from the generated
OpenAPI schema. New clients should use `/api/v1`.

The health endpoint is available at both `/health` and `/api/v1/health`.
Interactive API documentation is available at `/docs`.

## Available route groups

- `POST /api/v1/upload`
- `/api/v1/datasets` — list datasets and inspect dataset data, history, and status
- `/api/v1/datasets/{dataset_id}/analyze` — run deterministic analysis
- `/api/v1/datasets/{dataset_id}/anomalies` — list and inspect anomalies
- `/api/v1/datasets/{dataset_id}/performance` — retrieve performance metrics
- `/api/v1/datasets/{dataset_id}/reports` — generate and download reports
- `/api/v1/datasets/{dataset_id}/chat` — ask a question about a dataset
- `/api/v1/settings` — inspect and update application settings

Request and response models are documented in the generated OpenAPI schema.

## Identity and isolation

This versioning phase does not add authentication or tenant isolation. Dataset
access retains the existing application behavior. Do not expose this API to
untrusted networks until authentication and authorization are implemented.
