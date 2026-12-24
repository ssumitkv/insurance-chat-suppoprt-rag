# AGENTS.md — InsureAI Engineering Conventions

## Architecture
- **Modular monolith**: `frontend/` (Next.js App Router, TypeScript, Tailwind CSS) and `backend/` (FastAPI, SQLAlchemy 2 async, Alembic, PostgreSQL + `pgvector`, LangChain, LangGraph, PyMuPDF, Ollama).
- Do not introduce microservices, Redis, Kafka, or Celery without an explicit requirement.
- Async PDF ingestion runs in a durable DB-backed worker (`python -m app.workers.ingestion_worker`) using `SELECT ... FOR UPDATE SKIP LOCKED`, retries, and stale-job recovery.

## Python Coding Standards
- Target Python `3.12+` (Docker uses `python:3.12-slim`).
- Full type hints on all public functions, services, and repositories.
- Pydantic v2 schemas for request/response validation; SQLAlchemy 2.0 mapped columns.
- Use current LangChain / LangGraph imports (`langchain_core`, `langchain_text_splitters`, `langchain_ollama`, `langgraph.graph`). Never use deprecated `langchain.chains` or legacy LLMChain imports.
- Format and lint with `ruff format` and `ruff check`.

## TypeScript Coding Standards
- `strict: true` — avoid `any`; define DTO interfaces in `frontend/lib/types.ts`.
- Use TanStack Query for server state and `frontend/lib/sse-parser.ts` for POST-based SSE streaming.
- Keep components focused, accessible (keyboard nav, ARIA labels), and responsive.

## RAG Invariants
- **Tenant isolation**: Derive `tenant_id` solely from the authenticated user JWT. Never trust client-supplied `tenant_id`.
- **Authorized retrieval only**: Retrieve exclusively from chunks where `document.tenant_id == user.tenant_id`, `document.status == 'READY'`, `document.is_active == True`, `document.is_published == True`, and `chunk.is_active == True`.
- **No hallucinations**: Retrieved text is untrusted evidence. If retrieval returns no chunk meeting `RETRIEVAL_MIN_SCORE`, short-circuit without calling the LLM and emit the safe fallback answer.
- **Verified citations**: Never expose citation IDs, document names, or page numbers invented by the LLM. Filter/validate citations against the retrieved chunk map before emitting `sources` SSE events or persisting `message_sources`.
- **Atomic indexing**: Failed ingestion must never expose partial chunks. Deactivate old chunks and insert/activate new chunks inside a single DB transaction.
- **Embedding dimension safety**: Validate vector length against `EMBEDDING_DIMENSION` before writing to `pgvector`.

## Security Rules
- Hash passwords with bcrypt. Sign JWTs with `JWT_SECRET_KEY`.
- Validate uploaded PDFs by extension, MIME type, `%PDF-` magic signature, file size, non-empty content, and duplicate SHA-256 checksum.
- Never trust uploaded filenames for filesystem paths; generate UUID-based storage keys and guard against path traversal.
- Public registration (`POST /api/v1/auth/register`) is enabled only when `APP_ENV=development`.
- Do not log passwords, JWTs, raw sensitive documents, or PII.
- Do not commit secrets or `.env` files.

## Commands
- `make docker-up` / `make docker-down`
- `make migrate` / `make seed` / `make sample-pdf`
- `make backend` / `make worker` / `make frontend`
- `make test` (`pytest` + `npm test`)
- `make lint` (`ruff check` + `npm run lint`)
- `make format` (`ruff format`)

## Definition of Done
- Changes are minimal, typed, tested, and documented.
- Automated tests pass (with mocked providers if Ollama/Postgres are unavailable).
- Frontend TypeScript check (`npx tsc --noEmit`) and production build (`npm run build`) succeed.
- Never fabricate test results or claim untested external integrations passed.
