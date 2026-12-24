# InsureAI Architecture

## Overview

InsureAI is a modular monolith separating presentation, REST/SSE API, application services, RAG orchestration, asynchronous document ingestion, retrieval, model providers, persistence, storage, and authorization.

```text
Next.js Frontend (App Router, TypeScript, Tailwind)
  ├── Customer Chat (/chat, /chat/[conversationId])
  ├── Admin Dashboard & Analytics (/admin, /admin/analytics)
  ├── Document Management & PDF Viewer (/admin/documents, /admin/documents/[id])
  └── RAG Playground (/admin/playground)
          │
     REST / POST SSE
          ▼
FastAPI Backend (/api/v1)
  ├── Auth (JWT + bcrypt + RBAC + tenant scoping)
  ├── Conversations & Streaming Chat
  ├── Document Management & Protected File Serving
  ├── Admin Playground & Dashboard Stats
  └── Health Checks (/health/live, /health/ready)
          │
   ┌──────┴──────────────┐
   ▼                     ▼
LangGraph RAG       DB-Backed Ingestion Worker
   │                     │
   └──────┬──────────────┘
          ▼
LangChain Components + Provider Abstractions
  ├── LLM: Ollama (default) | OpenAI | Bedrock | Gemini stubs
  ├── Embeddings: Ollama nomic-embed-text (768 dims)
  └── Storage: Local FS (shared volume) | S3 stub
          │
          ▼
PostgreSQL 16 + pgvector (HNSW cosine index)
```

## Key Separation of Concerns

1. `app/api/` — HTTP/SSE transport, dependency injection, status codes.
2. `app/services/` — Business rules, ownership checks, orchestration.
3. `app/ingestion/` — PyMuPDF extraction, section-aware chunking, batched embedding, atomic indexing.
4. `app/workers/` — Durable job polling with `FOR UPDATE SKIP LOCKED`, retry backoff, stale-job recovery.
5. `app/rag/` — Typed LangGraph `StateGraph` (`rewrite -> retrieve -> validate -> generate`).
6. `app/providers/` — Protocols and factories for LLM, embeddings, storage, and OCR.
7. `app/models/` + `alembic/` — SQLAlchemy 2.0 ORM and versioned database migrations.
