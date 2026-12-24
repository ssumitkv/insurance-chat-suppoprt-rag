from datetime import date
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, Query, Response, UploadFile, status
from sqlalchemy import func, select

from app.api.dependencies import AdminUser, CurrentUser, DBSession, provide_storage
from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.models.ingestion_job import IngestionJob
from app.providers.storage import StorageProvider
from app.schemas import (
    ChunkListResponse,
    ChunkResponse,
    DocumentCategory,
    DocumentDetailResponse,
    DocumentListResponse,
    DocumentResponse,
    DocumentType,
    DocumentUpdateRequest,
    DocumentUploadResponse,
    IngestionJobResponse,
)
from app.services.document_service import (
    create_document_and_job,
    get_document_for_tenant,
    list_documents,
    publish_document,
    queue_reprocess,
    update_document,
)

admin_router = APIRouter(prefix="/admin/documents", tags=["admin-documents"])
public_router = APIRouter(prefix="/documents", tags=["documents"])


def _to_doc_response(doc: Document, chunk_count: int = 0) -> DocumentResponse:
    data = DocumentResponse.model_validate(doc)
    data.chunk_count = chunk_count
    return data


@admin_router.post("", response_model=DocumentUploadResponse, status_code=status.HTTP_202_ACCEPTED)
async def upload_document(
    admin: AdminUser,
    session: DBSession,
    storage: Annotated[StorageProvider, Depends(provide_storage)],
    file: UploadFile = File(...),
    name: str = Form(..., min_length=2, max_length=255),
    category: DocumentCategory = Form(...),
    document_type: DocumentType = Form(...),
    version: str = Form("1.0", min_length=1, max_length=64),
    effective_from: date | None = Form(default=None),
    effective_to: date | None = Form(default=None),
) -> DocumentUploadResponse:
    content = await file.read()
    doc, job = await create_document_and_job(
        session=session,
        storage=storage,
        tenant_id=admin.tenant_id,
        user_id=admin.id,
        name=name,
        category=category,
        document_type=document_type,
        version=version,
        effective_from=effective_from,
        effective_to=effective_to,
        filename=file.filename or "upload.pdf",
        content_type=file.content_type,
        data=content,
    )
    return DocumentUploadResponse(
        document_id=doc.id,
        job_id=job.id,
        status=doc.status,
        message="Document uploaded and queued for processing",
    )


@admin_router.get("", response_model=DocumentListResponse)
async def get_documents(
    admin: AdminUser,
    session: DBSession,
    search: str | None = Query(default=None),
    category: str | None = Query(default=None),
    doc_status: str | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> DocumentListResponse:
    rows, total = await list_documents(
        session,
        tenant_id=admin.tenant_id,
        search=search,
        category=category,
        status=doc_status,
        page=page,
        page_size=page_size,
    )
    return DocumentListResponse(
        items=[_to_doc_response(doc, cnt) for doc, cnt in rows],
        total=total,
        page=page,
        page_size=page_size,
    )


@admin_router.get("/{document_id}", response_model=DocumentDetailResponse)
async def get_document_detail(
    document_id: UUID, admin: AdminUser, session: DBSession
) -> DocumentDetailResponse:
    doc = await get_document_for_tenant(session, admin.tenant_id, document_id)
    chunk_count = (
        await session.execute(
            select(func.count(DocumentChunk.id)).where(
                DocumentChunk.document_id == doc.id,
                DocumentChunk.is_active.is_(True),
            )
        )
    ).scalar_one()
    jobs = list(
        (
            await session.execute(
                select(IngestionJob)
                .where(IngestionJob.document_id == doc.id)
                .order_by(IngestionJob.created_at.desc())
            )
        )
        .scalars()
        .all()
    )
    base = DocumentResponse.model_validate(doc)
    base.chunk_count = int(chunk_count)
    return DocumentDetailResponse(
        **base.model_dump(),
        extracted_text=doc.extracted_text,
        jobs=[IngestionJobResponse.model_validate(j) for j in jobs],
    )


@admin_router.patch("/{document_id}", response_model=DocumentResponse)
async def patch_document(
    document_id: UUID,
    payload: DocumentUpdateRequest,
    admin: AdminUser,
    session: DBSession,
) -> DocumentResponse:
    doc = await update_document(session, admin.tenant_id, document_id, payload)
    return _to_doc_response(doc)


@admin_router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    document_id: UUID, admin: AdminUser, session: DBSession
) -> Response:
    await update_document(
        session,
        admin.tenant_id,
        document_id,
        DocumentUpdateRequest(status="ARCHIVED", is_active=False),
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@admin_router.post("/{document_id}/reprocess", response_model=IngestionJobResponse)
async def reprocess_document(
    document_id: UUID, admin: AdminUser, session: DBSession
) -> IngestionJobResponse:
    job = await queue_reprocess(session, admin.tenant_id, document_id)
    return IngestionJobResponse.model_validate(job)


@admin_router.post("/{document_id}/publish", response_model=DocumentResponse)
async def publish_doc(
    document_id: UUID, admin: AdminUser, session: DBSession
) -> DocumentResponse:
    doc = await publish_document(session, admin.tenant_id, document_id)
    return _to_doc_response(doc)


@admin_router.get("/{document_id}/status", response_model=list[IngestionJobResponse])
async def get_document_status(
    document_id: UUID, admin: AdminUser, session: DBSession
) -> list[IngestionJobResponse]:
    await get_document_for_tenant(session, admin.tenant_id, document_id)
    jobs = (
        await session.execute(
            select(IngestionJob)
            .where(IngestionJob.document_id == document_id)
            .order_by(IngestionJob.created_at.desc())
        )
    ).scalars().all()
    return [IngestionJobResponse.model_validate(j) for j in jobs]


@admin_router.get("/{document_id}/chunks", response_model=ChunkListResponse)
async def get_document_chunks(
    document_id: UUID,
    admin: AdminUser,
    session: DBSession,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=100),
) -> ChunkListResponse:
    await get_document_for_tenant(session, admin.tenant_id, document_id)
    filters = [
        DocumentChunk.document_id == document_id,
        DocumentChunk.tenant_id == admin.tenant_id,
        DocumentChunk.is_active.is_(True),
    ]
    total = (await session.execute(select(func.count(DocumentChunk.id)).where(*filters))).scalar_one()
    chunks = (
        await session.execute(
            select(DocumentChunk)
            .where(*filters)
            .order_by(DocumentChunk.chunk_index.asc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
    ).scalars().all()
    return ChunkListResponse(
        items=[ChunkResponse.model_validate(c) for c in chunks],
        total=int(total),
        page=page,
        page_size=page_size,
    )


@admin_router.get("/{document_id}/file")
async def download_admin_document_file(
    document_id: UUID,
    admin: AdminUser,
    session: DBSession,
    storage: Annotated[StorageProvider, Depends(provide_storage)],
) -> Response:
    doc = await get_document_for_tenant(session, admin.tenant_id, document_id)
    pdf_bytes = storage.read(doc.storage_key)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'inline; filename="{doc.file_name}"'},
    )


@public_router.get("/{document_id}/file")
async def download_authorized_document_file(
    document_id: UUID,
    user: CurrentUser,
    session: DBSession,
    storage: Annotated[StorageProvider, Depends(provide_storage)],
) -> Response:
    result = await session.execute(
        select(Document).where(Document.id == document_id, Document.tenant_id == user.tenant_id)
    )
    doc = result.scalar_one_or_none()
    if doc is None:
        raise NotFoundError("Document not found", code="DOCUMENT_NOT_FOUND")
    if user.role != "ADMIN" and not (doc.is_active and doc.is_published and doc.status == "READY"):
        raise ForbiddenError("Document is not available for customer viewing", code="FORBIDDEN")
    pdf_bytes = storage.read(doc.storage_key)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'inline; filename="{doc.file_name}"'},
    )
