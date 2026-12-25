# InsureAI — AI-Powered Insurance Customer Support Platform

InsureAI is a full-stack Retrieval-Augmented Generation (RAG) customer support platform for insurance companies. Administrators upload policy PDFs that are asynchronously extracted, chunked, embedded, and indexed in PostgreSQL + `pgvector`. Customers chat in a clean, modern streaming UI backed by LangGraph orchestration with grounded, page-cited answers.

## Architecture

- **Frontend**: Next.js (App Router), TypeScript, Tailwind CSS, Lucide React, React Markdown, TanStack Query, Zod, custom POST SSE parser.
- **Backend**: Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2 (async), Alembic, PostgreSQL 16 + `pgvector`.
- **AI / RAG**: LangChain, LangGraph, PyMuPDF (`fitz`), Ollama (`llama3.2` + `nomic-embed-text`, 768 dims) with provider abstractions for OpenAI, AWS Bedrock, and Google Gemini.
- **Storage**: Local filesystem storage adapter (`backend/storage/`) with S3-compatible interface.
- **Async Worker**: Durable DB-backed ingestion worker (`app.workers.ingestion_worker`).

See [docs/architecture.md](docs/architecture.md), [docs/rag-design.md](docs/rag-design.md), [docs/api-contract.md](docs/api-contract.md), and [docs/decisions.md](docs/decisions.md).

## System Architecture


```mermaid
flowchart TD
    C[Customer] --> UI[Next.js Chat Interface]
    A[Admin] --> UI
    UI --> API[Python FastAPI Backend]

    API --> AUTH[JWT Authentication]
    API --> CHAT[Chat Service]
    API --> ADMIN[Document Management Service]

    CHAT --> LG[LangGraph RAG Workflow]
    LG --> LC[LangChain Retrieval Pipeline]
    LC --> EMB[Ollama Embedding Model]
    LC --> VDB[(PostgreSQL + pgvector)]
    LG --> LLM[Ollama LLM]
    LLM --> LG
    LG --> SSE[SSE Response Streaming]
    SSE --> UI

    ADMIN --> PDF[PDF Upload]
    PDF --> WORKER[Background Ingestion Worker]
    WORKER --> EXTRACT[PyMuPDF Text Extraction]
    EXTRACT --> CHUNK[Text Chunking]
    CHUNK --> EMB
    EMB --> VDB

    API --> DB[(PostgreSQL)]
    WORKER --> DB
```


## Prerequisites

- **Docker Desktop** (for PostgreSQL + `pgvector`, or full stack)
- **Ollama** running on the host machine (macOS Apple Silicon recommended)
- **Optional for non-Docker dev**: Python 3.12, Node.js 20+

## Pull Local Ollama Models

```bash
ollama pull llama3.2
ollama pull nomic-embed-text
```

> **Note on Google Antigravity model**: An IDE/chat agent model cannot be invoked directly as an external inference server by Docker containers. InsureAI uses **Ollama** by default for local, zero-cost execution (`LLM_PROVIDER=ollama`, `EMBEDDING_PROVIDER=ollama`), and exposes clean provider abstractions (`openai`, `bedrock`, `gemini` stubs) so you can plug in an API-backed provider whenever you supply credentials.

## Quick Start (Docker Compose)

1. Copy environment files:
   ```bash
   cp backend/.env.example backend/.env
   cp frontend/.env.example frontend/.env.local
   ```
   (Change `JWT_SECRET_KEY` for any non-local environment.)

2. Start PostgreSQL, backend (auto-migrates), ingestion worker, and frontend:
   ```bash
   make docker-up
   ```

3. Seed demo users (development only):
   ```bash
   docker compose exec backend python -m scripts.seed
   ```

4. Generate the fictional sample policy PDF (if not already present):
   ```bash
   docker compose exec backend python -m scripts.create_sample_pdf
   ```

5. Open the app:
   - Customer Chat: http://localhost:3000/chat
   - Admin Portal: http://localhost:3000/admin
   - API Docs (OpenAPI): http://localhost:8000/docs

### Development Seed Accounts (Local Only — Do NOT use in production)

| Role | Email | Password |
|---|---|---|
| `ADMIN` | `admin@insureai.local` | `AdminPass123!` |
| `CUSTOMER` | `customer@insureai.local` | `CustomerPass123!` |

## Local Development (Without Full Docker)

```bash
make setup       # Creates .venv (Python 3.12), installs backend & frontend deps
make db-up       # Starts PostgreSQL + pgvector in Docker
make migrate     # Runs Alembic migrations
make seed        # Seeds default tenant & demo users
make backend     # Starts FastAPI on :8000
make worker      # Starts ingestion worker (separate terminal)
make frontend    # Starts Next.js on :3000 (separate terminal)
```

On macOS, containers reach host Ollama at `http://host.docker.internal:11434`. When running the backend directly on the host, set `LLM_BASE_URL=http://localhost:11434` and `EMBEDDING_BASE_URL=http://localhost:11434` in `backend/.env`.

## End-to-End Workflow

1. Log in as **Admin** (`admin@insureai.local`).
2. Go to **Documents** -> **Upload PDF**, select `sample-data/insureai-health-secure-gold-sample.pdf`.
3. Wait for status to progress: `UPLOADED` -> `EXTRACTING` -> `CHUNKING` -> `EMBEDDING` -> `INDEXING` -> `READY`.
4. Open the document to inspect **Extracted Text**, **Chunks**, **PDF Preview**, and **Processing History**.
5. Click **Publish** to make the document retrievable in Customer Chat.
6. Test queries in **RAG Playground** to inspect rewritten queries, scores, page numbers, context, and latencies.
7. Log in as **Customer** (`customer@insureai.local`) and ask:
   - *"What is the maternity waiting period?"* -> Follow up: *"What about the maximum amount?"*
   - *"Are pre-existing diseases covered?"*
   - *"How do I initiate a cashless claim?"*
   - *"Does my policy cover astronaut travel insurance?"* (tests safe insufficient-context refusal)
8. Click any citation badge to open the protected PDF viewer at the exact page.

## Running Tests & Quality Checks

```bash
make test          # Backend pytest + Frontend vitest
make test-backend  # pytest (uses mocked LLM/embeddings)
make test-frontend # vitest
make lint          # ruff check + eslint
make format        # ruff format
```

## Troubleshooting

- **Ollama unreachable from Docker**: Ensure Ollama is running (`ollama serve`) and bound appropriately. On macOS Docker Desktop, `host.docker.internal:11434` is used automatically.
- **Embedding dimension mismatch**: Ensure `EMBEDDING_DIMENSION` matches `nomic-embed-text` (`768`). See [docs/rag-design.md](docs/rag-design.md) for rebuilding the HNSW index if changing dimensions.
- **Scanned PDF error**: InsureAI flags PDFs with insufficient extractable text as `FAILED` (`NEEDS_OCR`) instead of indexing empty pages.

## Known Limitations (MVP)

- Semantic vector search only (hybrid BM25 + vector + reranking documented for roadmap).
- OCR interface defined, but OCR extraction is not implemented in MVP.
- OpenAI, AWS Bedrock, Gemini, and S3 adapters are typed extension stubs (Ollama + local storage active by default).
- Single active default tenant in seed data (full multi-tenant isolation enforced in DB schema and queries).

## Future Roadmap

OpenAI / Bedrock / Gemini providers, S3 storage, OCR (Textract/Tesseract), hybrid search + RRF, cross-encoder reranking, parent-child retrieval, semantic caching, LangSmith tracing, claims API integration, human handoff, voice/WhatsApp, rate limiting, SSO.


## Screens

![ Screen](docs/images/login-screen.png)
![ Screen](docs/images/document-upload.png)
![ Screen](docs/images/RAG-play-ground.png)
![ Analytics Screen](docs/images/analytics-screen.png)
![ Screen](docs/images/customer-query-sample.png)


