# InsureAI RAG Design

## Workflow (LangGraph `StateGraph`)

```text
START
  -> rewrite   (skip for standalone queries; rewrite follow-ups using recent chat history)
  -> retrieve  (pgvector cosine search, strict tenant/READY/active/published filters)
  -> validate  (short-circuit if no chunks meet RETRIEVAL_MIN_SCORE)
  -> generate  (grounded prompt, streaming tokens, verified citation filtering)
END
```

## Retrieval Filtering (Mandatory Invariants)

Every vector query enforces:
- `document_chunks.tenant_id = :tenant_id`
- `documents.tenant_id = :tenant_id`
- `documents.status = 'READY'`
- `documents.is_active = TRUE`
- `documents.is_published = TRUE`
- `document_chunks.is_active = TRUE`
- Optional `documents.id = :document_id`

Similarity is computed as `1 - (embedding <=> query_vector)` (cosine similarity) and filtered by `RETRIEVAL_MIN_SCORE` (default `0.65`, configurable). Top-K retrieval defaults to `8`; context builder deduplicates overlapping chunks and caps final context at `5` chunks within `MAX_CONTEXT_TOKENS`.

## Prompt Safety & Grounding

- Retrieved text is delimited and explicitly marked as **untrusted evidence**.
- Prompt forbids inventing coverage, limits, waiting periods, claim status, or eligibility.
- Model never guarantees claim approval.
- Citations use stable IDs (`S1`, `S2`, ...). Before emitting `sources` or persisting `message_sources`, the backend validates every referenced ID against the authorized retrieved chunk map.

## Changing `EMBEDDING_DIMENSION`

If you switch from `nomic-embed-text` (768 dims) to another embedding model with a different dimension (e.g. 1024 or 1536):

1. Update `EMBEDDING_MODEL` and `EMBEDDING_DIMENSION` in `.env`.
2. Create an Alembic migration to alter the column and rebuild the HNSW index:
   ```sql
   DROP INDEX IF EXISTS ix_document_chunks_embedding_hnsw;
   ALTER TABLE document_chunks ALTER COLUMN embedding TYPE vector(1536);
   UPDATE document_chunks SET embedding = NULL, is_active = FALSE;
   CREATE INDEX ix_document_chunks_embedding_hnsw
     ON document_chunks USING hnsw (embedding vector_cosine_ops);
   ```
3. Reprocess all documents via `POST /api/v1/admin/documents/{id}/reprocess`.
4. Do not mix embeddings from different models or dimensions in the same index.
