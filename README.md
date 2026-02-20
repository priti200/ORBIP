# ORBIP - Operational Risk & Business Impact Intelligence Platform

ORBIP converts operational incident data into business-facing decisions.  
Instead of stopping at "severity", it quantifies expected revenue loss, SLA impact, recurrence risk, and preventive-action ROI so engineering and leadership can prioritize the right work.

## Table of Contents

1. [What This Project Does](#what-this-project-does)
2. [Core Capabilities](#core-capabilities)
3. [System Architecture](#system-architecture)
4. [Tech Stack](#tech-stack)
5. [Repository Structure](#repository-structure)
6. [Domain Model and Data Flow](#domain-model-and-data-flow)
7. [Scoring and Financial Formulas](#scoring-and-financial-formulas)
8. [API Reference](#api-reference)
9. [Frontend Pages and UX Mapping](#frontend-pages-and-ux-mapping)
10. [Configuration and Environment Variables](#configuration-and-environment-variables)
11. [Local Development Setup](#local-development-setup)
12. [Database and Migrations](#database-and-migrations)
13. [Seed Data and Utility Scripts](#seed-data-and-utility-scripts)
14. [Deployment (Render)](#deployment-render)
15. [Operational Notes and Known Limitations](#operational-notes-and-known-limitations)
16. [Troubleshooting](#troubleshooting)
17. [Security and Compliance Considerations](#security-and-compliance-considerations)
18. [Roadmap Ideas](#roadmap-ideas)
19. [License](#license)

## What This Project Does

ORBIP provides a decision layer for IT operations and SRE workflows.

Given incidents and service metadata, it answers questions like:

- "How much money did this outage likely cost?"
- "Which recurring issue should we fix first?"
- "Which preventive investment has the best ROI?"
- "Which services are trending toward higher business risk?"

## Core Capabilities

- Service inventory with business criticality and SLA thresholds.
- Incident ingestion with optional AI/rule-based field extraction.
- Automatic calculation of:
  - estimated revenue loss
  - SLA breach flag
  - decision risk score
- Recurrence grouping for repeated problem patterns.
- ROI modeling for preventive actions.
- Executive analytics:
  - service risk ranking
  - SLA compliance
  - financial impact
  - problem priority matrix
  - ROI analysis
  - monthly incident trend
- Executive summary reporting endpoint.
- Admin endpoints for bulk recalculation and auto-clustering.

## System Architecture

```text
React (Vite + Tailwind + Recharts)
        |
        | REST/JSON
        v
FastAPI application
  |- Routes (services, incidents, analytics, reports, preventive-actions, admin)
  |- Domain services (risk, ROI, revenue loss, SLA, extraction, clustering)
  |- SQLAlchemy ORM
        |
        v
PostgreSQL (production) / SQLite (local dev option)
```

## Tech Stack

### Backend

- Python 3.10+
- FastAPI
- SQLAlchemy 2.x
- Pydantic v2 + pydantic-settings
- Alembic
- Uvicorn

### Frontend

- React 18
- Vite 5
- Tailwind CSS 3
- Recharts
- Axios
- React Router v6
- Lucide icons

### AI Integration

- Groq-compatible chat-completions API endpoint
- Model default: `llama-3.3-70b-versatile`
- Graceful rule-based fallback when AI is unavailable

## Repository Structure

```text
ImpactIQ/
|- backend/
|  |- app/
|  |  |- main.py                  # FastAPI app bootstrap
|  |  |- config.py                # environment-driven settings
|  |  |- database.py              # SQLAlchemy engine + session
|  |  |- models.py                # ORM models
|  |  |- schemas.py               # request/response schemas
|  |  |- routes/
|  |  |  |- services.py
|  |  |  |- incidents.py
|  |  |  |- analytics.py
|  |  |  |- reports.py
|  |  |  |- preventive_actions.py
|  |  |  |- admin.py
|  |  |- services/
|  |     |- business_logic.py
|  |     |- revenue_model.py
|  |     |- sla_analysis.py
|  |     |- risk_scoring.py
|  |     |- roi_model.py
|  |     |- extraction.py
|  |     |- clustering.py
|  |- alembic/
|  |- scripts/
|  |  |- recalculate_metrics.py
|  |  |- export_report.py
|  |- seed_data.py
|  |- requirements.txt
|- frontend/
|  |- src/
|  |  |- App.jsx
|  |  |- api.js
|  |  |- components/
|  |  |- pages/
|  |- vite.config.js
|  |- tailwind.config.js
|- render.yaml                    # infra as code for Render deployment
|- README.md
```

## Domain Model and Data Flow

### Entities

- `Service`
  - name, criticality score, revenue per hour, SLA threshold
- `Incident`
  - service linkage, severity, duration, failure percentage, extracted metadata
  - computed fields: revenue loss, SLA breach flag, decision risk score
- `ChangeLog`
  - change management metadata (present in schema, not yet deeply surfaced in UI)
- `PreventiveAction`
  - candidate remediation with implementation cost, expected recurrence reduction, computed ROI

### Incident Processing Flow

1. Incident is submitted via `POST /incidents/`.
2. Backend validates service exists.
3. If `raw_description` exists:
   - attempt AI extraction when enabled and API key configured
   - otherwise use deterministic regex/keyword rules
4. If recurrence group is absent and root cause exists, generate recurrence group ID.
5. Run business logic:
   - revenue loss calculation
   - SLA breach check
   - recurrence count lookup
   - risk score calculation
6. Persist incident with computed fields.

### Preventive Action Flow

1. Preventive action is created via `POST /preventive-actions/`.
2. Backend calculates annual loss estimate for the action's recurrence group.
3. Backend computes ROI percentage.
4. Action is persisted and exposed in ROI analytics.

## Scoring and Financial Formulas

### 1) Revenue Loss

```text
estimated_revenue_loss =
  (failure_percentage / 100)
  * avg_revenue_per_hour
  * (duration_minutes / 60)
```

### 2) SLA Breach

```text
sla_breach_flag = duration_minutes > service.sla_threshold_minutes
```

### 3) Decision Risk Score

```text
decision_risk_score =
  (severity_weight * severity)
  + (escalation_delay_weight * escalation_delay_minutes)
  + (recurrence_weight * recurrence_count)
  + (sla_breach_weight * sla_breach_flag)
  + (criticality_weight * business_criticality_score)
```

Weights are configurable in environment settings.

### 4) Annual Loss Estimate for a Recurrence Group

Computed from recent incidents in the lookback window (`RECURRENCE_LOOKBACK_DAYS`), effectively equivalent to grouped total loss in that window.

### 5) Preventive ROI

```text
roi_percent =
  ((annual_loss_estimate * recurrence_reduction_fraction) - implementation_cost)
  / implementation_cost
  * 100
```

### 6) Priority and ROI Bands

Risk priority:

- `Critical`: score >= `PRIORITY_CRITICAL_THRESHOLD`
- `High`: score >= `PRIORITY_HIGH_THRESHOLD`
- `Medium`: score >= `PRIORITY_MEDIUM_THRESHOLD`
- `Low`: otherwise

ROI category:

- `Excellent`: >= `ROI_EXCELLENT_THRESHOLD`
- `Good`: >= `ROI_GOOD_THRESHOLD`
- `Fair`: >= `ROI_FAIR_THRESHOLD`
- `Poor`: otherwise

## API Reference

Base URL (local): `http://localhost:8000`

### Health

- `GET /`
  - basic status payload
- `GET /health`
  - health payload

### Services (`/services`)

- `POST /services/` create service
- `GET /services/` list services
- `GET /services/{service_id}` get one service
- `PATCH /services/{service_id}` partial update
- `DELETE /services/{service_id}` delete service

### Incidents (`/incidents`)

- `POST /incidents/` create incident and auto-compute metrics
- `GET /incidents/` list incidents
  - optional filters: `service_id`, `severity`, `sla_breach`, `skip`, `limit`
- `GET /incidents/{incident_id}`
- `PATCH /incidents/{incident_id}` update and recompute metrics
- `DELETE /incidents/{incident_id}`

Example incident payload:

```json
{
  "service_id": 1,
  "severity": 4,
  "start_time": "2026-02-20T10:00:00Z",
  "duration_minutes": 45,
  "failure_percentage": 80,
  "raw_description": "Database connection pool exhausted. Escalated after 15 minutes.",
  "escalation_delay_minutes": 0,
  "root_cause_category": null,
  "recurrence_group_id": null
}
```

### Analytics (`/analytics`)

- `GET /analytics/service-risk-ranking`
- `GET /analytics/sla-compliance`
- `GET /analytics/financial-impact`
- `GET /analytics/problem-priority-matrix`
- `GET /analytics/roi-analysis`
- `GET /analytics/monthly-incident-trend?months=6`

### Reports (`/reports`)

- `GET /reports/executive-summary`
  - returns top risks, quarterly loss, SLA trend, action priority, ROI-backed plan

### Preventive Actions (`/preventive-actions`)

- `POST /preventive-actions/`
- `GET /preventive-actions/`
- `GET /preventive-actions/{action_id}`
- `PATCH /preventive-actions/{action_id}`
- `DELETE /preventive-actions/{action_id}`
- `POST /preventive-actions/{action_id}/recalculate-roi`

### Admin (`/admin`)

- `GET /admin/stats`
- `POST /admin/recalculate-all-incidents`
- `POST /admin/auto-cluster-incidents`
- `GET /admin/config`
- `GET /admin/health`

## Frontend Pages and UX Mapping

Routes in `frontend/src/App.jsx`:

- `/` -> Executive Overview
  - KPI cards, risk heatmap, monthly trend charts
- `/service-risk` -> Service Risk Analysis
  - service-level deep dive, trends, recurrence, loss attribution
- `/problem-priority` -> Problem Prioritization
  - sortable/filterable matrix of recurring issues
- `/preventive-roi` -> Preventive ROI Analysis
  - top recommendation + ROI ranking chart

Frontend API client (`frontend/src/api.js`) maps directly to backend endpoints using `axios`.

## Configuration and Environment Variables

Settings are loaded from `backend/app/config.py` and optionally `.env`.

### Core App

- `APP_NAME`
- `VERSION`
- `DEBUG`

### Database

- `DATABASE_URL`

### Risk Weights

- `RISK_WEIGHT_SEVERITY`
- `RISK_WEIGHT_ESCALATION_DELAY`
- `RISK_WEIGHT_RECURRENCE`
- `RISK_WEIGHT_SLA_BREACH`
- `RISK_WEIGHT_CRITICALITY`

### Thresholds

- `RECURRENCE_LOOKBACK_DAYS`
- `PRIORITY_CRITICAL_THRESHOLD`
- `PRIORITY_HIGH_THRESHOLD`
- `PRIORITY_MEDIUM_THRESHOLD`
- `ROI_EXCELLENT_THRESHOLD`
- `ROI_GOOD_THRESHOLD`
- `ROI_FAIR_THRESHOLD`

### AI

- `AI_SERVICE_ENABLED`
- `AI_API_BASE_URL`
- `AI_MODEL_NAME`
- `AI_API_KEY`
- `AI_MAX_RETRIES`
- `AI_TIMEOUT_SECONDS`

### CORS

- `CORS_ORIGINS` (list)

### Frontend

- `VITE_API_BASE_URL`
  - if omitted in local dev, Vite proxy uses `/api -> http://localhost:8000`

## Local Development Setup

## Prerequisites

- Python 3.10+
- Node.js 18+
- npm 9+
- PostgreSQL (optional for local; can also use SQLite URL)

### 1) Backend Setup

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create `backend/.env` (example values):

```env
APP_NAME=ORBIP - Operational Risk & Business Impact Intelligence Platform
VERSION=1.0.0
DEBUG=False

# Use PostgreSQL in shared/dev/staging environments
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/orbip

# Optional local SQLite alternative
# DATABASE_URL=sqlite:///./orbip.db

AI_SERVICE_ENABLED=True
AI_MODEL_NAME=llama-3.3-70b-versatile
AI_API_BASE_URL=https://api.groq.com/openai/v1/chat/completions
AI_API_KEY=
```

Initialize and seed:

```powershell
python seed_data.py
```

Run API:

```powershell
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open docs: `http://localhost:8000/docs`

### 2) Frontend Setup

```powershell
cd frontend
npm install
npm run dev
```

Frontend runs on `http://localhost:5173`.

## Database and Migrations

Alembic is configured in `backend/alembic.ini` with initial migration:

- `0001_create_core_tables.py`

Typical commands:

```powershell
cd backend
alembic upgrade head
alembic revision --autogenerate -m "describe_change"
alembic upgrade head
```

Notes:

- `init_db()` in app startup currently calls `Base.metadata.create_all(...)` as well.
- In production, prefer migration-only schema management to avoid drift.

## Seed Data and Utility Scripts

### Seed Data

`backend/seed_data.py` creates:

- 6 services
- ~33 incidents across recurring and one-off patterns
- 3 preventive actions with computed ROI

Run:

```powershell
cd backend
python seed_data.py
```

### Recalculate Metrics

`backend/scripts/recalculate_metrics.py`

- recalculates all incident metrics
- auto-assigns recurrence groups where missing
- recalculates all preventive-action ROI values

Run:

```powershell
cd backend
python scripts/recalculate_metrics.py
```

### Export Report

`backend/scripts/export_report.py`

- generates JSON executive summary to timestamped file

Run:

```powershell
cd backend
python scripts/export_report.py
```

## Deployment (Render)

`render.yaml` defines:

1. Managed PostgreSQL service (`orbip-db`)
2. Python web service (`orbip-backend`)
3. Static frontend service (`orbip-frontend`)

Highlights:

- Backend start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Frontend build output: `frontend/dist`
- Frontend rewrites all routes to `index.html` for SPA routing
- `VITE_API_BASE_URL` is wired from backend service URL

Required manual secret on Render dashboard:

- `AI_API_KEY`

## Operational Notes and Known Limitations

- No authentication/authorization is implemented yet.
- No automated test suite is currently present.
- API response contract mismatch exists:
  - frontend calls `GET /reports/executive-summary?days=...`
  - backend endpoint currently ignores/does not define `days` query param
- Some text encoding artifacts exist in a few script log strings.
- `create_all` + Alembic together can lead to migration policy ambiguity.

## Troubleshooting

### Backend fails to start (DB connection)

- Verify `DATABASE_URL` format.
- Confirm Postgres is reachable.
- For local quickstart, use `sqlite:///./orbip.db`.

### Frontend cannot reach API

- Ensure backend is running on `:8000`.
- If using Vite proxy, requests should target `/api/...`.
- In deployed mode, set `VITE_API_BASE_URL` to backend URL.

### AI extraction not working

- Check `AI_SERVICE_ENABLED=True`
- Check `AI_API_KEY` present and valid
- Check outbound network access from runtime
- Confirm model name is supported by configured provider

### Empty dashboards

- Seed demo data: `python seed_data.py`
- Check `/admin/stats` for record counts

## Security and Compliance Considerations

Current codebase status:

- no user auth
- no role-based access control
- no tenant isolation
- no PII classification workflow

Before production use:

- add auth (OIDC/JWT)
- add authorization policies per endpoint
- add audit logging for writes/admin actions
- secure secrets with a vault/secret manager
- add rate limits and API gateway controls
- add backup/restore and data retention policies

## Roadmap Ideas

- Add unit/integration tests for scoring and API routes.
- Add CI pipeline (lint, tests, migration checks).
- Add incident ingestion connectors (PagerDuty/Jira/Datadog).
- Add embeddings-based similarity clustering.
- Add scenario simulation for preventive action portfolios.
- Add PDF report export and scheduled email delivery.
- Add role-based dashboards for SRE, engineering manager, and executives.

## License

MIT
