# AI Document Intelligence Platform

Enterprise document intelligence system: upload documents, and an async pipeline
runs OCR, classification, entity extraction, and summarization, then indexes
everything for semantic search and RAG chat.

## Architecture

```
Streamlit (dashboard) ──▶ Django API (auth, projects, documents, orchestration)
                                │
                                ├──▶ PostgreSQL (relational data of record)
                                ├──▶ Redis + Celery (async pipeline queue)
                                └──▶ FastAPI AI service (OCR, embeddings, NLP)
                                            │
                                            ├──▶ ChromaDB (vector store)
                                            └──▶ local ML models (or OpenAI, if configured)
```

**Why two backend services instead of one?** Django owns auth, RBAC, relational
data, and orchestration — things it's good at. FastAPI hosts the ML models
(OCR, embeddings, classification, NER, summarization, RAG) behind a clean
internal API, so the heavy Python ML dependencies stay isolated from the web
tier and can be scaled/deployed independently. Django never talks to ChromaDB
or the ML models directly — it always goes through the FastAPI service.

## Processing pipeline

Each upload triggers a Celery chain:

```
Upload → Virus scan (hook) → Text extraction (OCR fallback) → Chunking →
Embedding (ChromaDB) → Classification → Entity extraction → Summarization → Ready
```

Every step updates `Document.status` so the UI shows live progress, retries
independently up to 3 times, and marks the document `failed` with a message
if a step can't recover.

## What's real vs. what's simplified here

This is a genuine, runnable implementation of every module in the architecture
doc — not a mockup. To get you a working system today rather than a 12-week
enterprise rollout, a few things are intentionally simplified and called out
so you know what to harden before production traffic:

| Area | What's implemented | What a full production build would add |
|---|---|---|
| Virus scanning | Hook point in the pipeline (`virus_scan_document` task) | Real integration (ClamAV / cloud AV API) |
| Classification | Local zero-shot model (`distilbart-mnli`), no training data needed | Fine-tuned classifier on your actual document taxonomy |
| Summarization / Chat | Local HF models by default; drop in an `OPENAI_API_KEY` for higher quality | Evaluation harness, prompt versioning, guardrails |
| Auth | JWT + 4-role RBAC (admin/manager/analyst/viewer) | SSO/SAML, per-project fine-grained ACLs |
| Storage | Local filesystem volume (`media_data`) | S3/GCS with signed URLs, lifecycle policies |
| Observability | Structured logging + audit log table | Centralized logging (ELK/Datadog), tracing, alerting |
| Deployment | Docker Compose (single host) | Kubernetes, autoscaling, blue/green deploys |
| Embedding metadata | Vectors are stored (and are the source of truth) in ChromaDB | The `EmbeddingChunk` Django model exists in the schema but isn't yet synced row-per-chunk from the AI service — wire that up if you need chunk-level metadata queryable from Postgres |

None of these are stubs that return fake data — the pipeline genuinely OCRs,
embeds, classifies, extracts entities, summarizes, and answers questions
against your documents end to end.

## Quick start

```bash
cp deployment/.env.example deployment/.env   # already pre-filled with dev defaults in .env
make up                                       # builds and starts every service
make migrate                                  # apply Django migrations
make superuser                                # create an admin login
```

Then open:
- **Streamlit dashboard**: http://localhost:8501
- **Django API docs (Swagger)**: http://localhost:8000/api/docs/
- **FastAPI AI service health**: http://localhost:9000/health

First run will download the ML models (embedding model, spaCy, classification,
summarization, QA) — expect the first document to take a few minutes while
models load; subsequent documents are fast.

## Running tests

```bash
make test-django     # pytest + coverage for the Django API
make test-fastapi     # pytest for the FastAPI service (chunking, health)
```

CI (`.github/workflows/ci.yml`) runs both test suites plus a full
`docker compose build` on every push/PR.

## Folder structure

```
backend/django_api/        # Auth, Projects, Documents, Analytics, Audit, Celery pipeline
backend/fastapi_ai/         # OCR, chunking, embeddings, classification, NER, summarization, RAG
frontend/streamlit_dashboard/  # Upload, explore, chat, analytics UI
deployment/                 # .env files
docs/                       # (add architecture diagrams / ADRs here)
tests/                      # (top-level integration/e2e tests go here)
.github/workflows/ci.yml    # CI pipeline
docker-compose.yml
Makefile
```

## API surface (Django, JWT-protected unless noted)

| Endpoint | Purpose |
|---|---|
| `POST /api/auth/register/` | Create account (public) |
| `POST /api/auth/login/` | Get JWT access/refresh tokens (public) |
| `GET/PATCH /api/auth/me/` | Current user profile |
| `GET/POST /api/projects/` | List/create projects |
| `GET/POST /api/documents/` | List/upload documents |
| `GET /api/documents/{id}/` | Full detail: text, entities, summary |
| `POST /api/documents/{id}/reprocess/` | Re-run the pipeline |
| `POST /api/projects/{id}/search/` | Semantic search over a project |
| `POST /api/chat-sessions/` | Start a RAG chat session |
| `POST /api/chat-sessions/{id}/message/` | Ask a question (RAG) |
| `GET /api/analytics/overview/` | Platform KPIs |
| `GET /api/audit/logs/` | Audit trail (manager/admin only) |

## Security notes

- The FastAPI AI service is never exposed to the internet — only reachable
  from Django on the internal Docker network, authenticated with a shared
  internal API key (`AI_SERVICE_API_KEY`).
- Change every secret in `deployment/.env` (`SECRET_KEY`, `JWT_SIGNING_KEY`,
  `AI_SERVICE_API_KEY`, database password) before deploying anywhere real.
- File uploads are validated by extension and size (`MAX_UPLOAD_SIZE_MB`) —
  add content-based (magic byte) validation and AV scanning before production use.
