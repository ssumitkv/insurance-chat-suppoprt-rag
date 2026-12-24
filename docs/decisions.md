# Architecture Decision Log

## ADR-001: Modular Monolith with DB-Backed Worker
- **Decision**: Use a single FastAPI codebase for API and ingestion worker, backed by PostgreSQL (`SELECT ... FOR UPDATE SKIP LOCKED`), instead of Redis + Celery.
- **Rationale**: Keeps MVP simple, durable across restarts, and lightweight for Apple Silicon 16 GB RAM.

## ADR-002: Dockerized Python 3.12 Runtime
- **Decision**: Target Python 3.12 (`python:3.12-slim`) in Docker and `pyproject.toml`.
- **Rationale**: Guarantees prebuilt wheels for `asyncpg`, `pymupdf`, `pydantic-core`, and full LangChain/LangGraph compatibility regardless of host Python version.

## ADR-003: Local Ollama Default with Extensible Provider Abstraction
- **Decision**: Default to Ollama (`llama3.2` + `nomic-embed-text`, 768 dims) with protocol-based adapters for OpenAI, AWS Bedrock, and Google Gemini.
- **Rationale**: Runs completely locally with zero paid API dependency. Note: IDE/chat agent models (such as Antigravity) do not expose a standalone inference endpoint to external containers.

## ADR-004: Strict Development-Only Public Registration
- **Decision**: Gate `POST /api/v1/auth/register` behind `APP_ENV=development`.
- **Rationale**: Convenient for local testing while preventing unintended open signup in production deployments.

## ADR-005: Separate `READY` and `is_published` States
- **Decision**: Indexing completes at `status=READY`, while customer retrieval requires `is_published=True` and `is_active=True`.
- **Rationale**: Lets admins inspect extracted text and chunks before exposing policy updates to customers.
