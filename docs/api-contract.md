# InsureAI API Contract (`/api/v1`)

Interactive OpenAPI documentation is served at `http://localhost:8000/docs`.

## Auth
- `POST /api/v1/auth/login` — Email/password login, returns `{ access_token, token_type, user }`.
- `POST /api/v1/auth/register` — Development-only customer signup (`APP_ENV=development`).
- `GET /api/v1/auth/me` — Current authenticated user profile.

## Admin Documents (`ADMIN` role required)
- `POST /api/v1/admin/documents` — Multipart upload (`file`, `name`, `category`, `document_type`, `version`, optional `effective_from`, `effective_to`). Returns `202 Accepted` `{ document_id, job_id, status, message }`.
- `GET /api/v1/admin/documents` — Paginated list with `search`, `category`, `status`, `page`, `page_size`.
- `GET /api/v1/admin/documents/{id}` — Document details + latest ingestion job + extracted page summary.
- `PATCH /api/v1/admin/documents/{id}` — Update metadata, `is_active`, or archive status.
- `DELETE /api/v1/admin/documents/{id}` — Archive document and deactivate its chunks.
- `POST /api/v1/admin/documents/{id}/reprocess` — Queue a new ingestion job.
- `POST /api/v1/admin/documents/{id}/publish` — Publish a `READY` document (`is_published=true`).
- `GET /api/v1/admin/documents/{id}/status` — Processing status & job history.
- `GET /api/v1/admin/documents/{id}/chunks` — Paginated chunk inspector.
- `GET /api/v1/admin/documents/{id}/file` — Protected PDF stream.

## Customer Document Viewing (Tenant-scoped)
- `GET /api/v1/documents/{id}/file` — Streams PDF for published, active, `READY` documents in the user's tenant (admins may also view unpublished docs).

## Conversations & Streaming Chat
- `POST /api/v1/conversations`
- `GET /api/v1/conversations`
- `GET /api/v1/conversations/{id}`
- `DELETE /api/v1/conversations/{id}`
- `GET /api/v1/conversations/{id}/messages`
- `POST /api/v1/conversations/{id}/messages` — `Accept: text/event-stream`.
  Events:
  - `event: status` `{"stage": "REWRITING_QUERY" | "RETRIEVING" | "GENERATING"}`
  - `event: token` `{"text": "..."}`
  - `event: sources` `{"sources": [...]}`
  - `event: done` `{"message_id": "uuid"}`
  - `event: error` `{"code": "...", "message": "..."}`

## Feedback
- `POST /api/v1/messages/{id}/feedback` — `{ rating: "UP" | "DOWN", comment?: string }`.

## Admin Playground & Dashboard (`ADMIN` role required)
- `POST /api/v1/admin/playground/retrieve`
- `POST /api/v1/admin/playground/chat`
- `GET /api/v1/admin/dashboard/stats`
- `GET /api/v1/admin/analytics/overview`

## Health
- `GET /api/v1/health/live`
- `GET /api/v1/health/ready`
