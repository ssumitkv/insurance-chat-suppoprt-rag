import hashlib
from pathlib import Path
from uuid import UUID

from sqlalchemy import func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.exceptions import ConflictError, NotFoundError, ValidationAppError
from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.models.ingestion_job import IngestionJob
from app.providers.storage import StorageProvider
from app.schemas import DocumentUpdateRequest


def validate_pdf_upload(filename: str, content_type: str | None, data: bytes) -> str:
    settings = get_settings()
    if not filename or Path(filename).suffix.lower() != ".pdf":
        raise ValidationAppError("Only PDF files (.pdf) are allowed", code="INVALID_FILE_TYPE")

    if content_type and content_type not in ("application/pdf", "application/octet-stream"):
        raise ValidationAppError("Invalid MIME type; expected application/pdf", code="INVALID_MIME")

    if not data:
        raise ValidationAppError("Uploaded file is empty", code="EMPTY_FILE")

    if len(data) > settings.max_upload_size_bytes:
        raise ValidationAppError(
            f"File exceeds maximum allowed size of {settings.max_upload_size_mb} MB",
            code="FILE_TOO_LARGE",
        )

    if not data.startswith(b"%PDF-"):
        raise ValidationAppError("File content is not a valid PDF document", code="INVALID_PDF")

    return hashlib.sha256(data).hexdigest()


async def create_document_and_job(
    session: AsyncSession,
    storage: StorageProvider,
    *,
    tenant_id: UUID,
    user_id: UUID,
    name: str,
    category: str,
    document_type: str,
    version: str,
    effective_from,
    effective_to,
    filename: str,
    content_type: str | None,
    data: bytes,
) -> tuple[Document, IngestionJob]:
    checksum = validate_pdf_upload(filename, content_type, data)

    dup = await session.execute(
        select(Document).where(
            Document.tenant_id == tenant_id,
            Document.checksum == checksum,
            Document.status != "ARCHIVED",
        )
    )
    if dup.scalar_one_or_none() is not None:
        raise ConflictError(
            "A document with identical file contents already exists in this tenant",
            code="DUPLICATE_DOCUMENT",
        )

    storage_key = storage.generate_key(tenant_id=tenant_id, extension=".pdf")
    file_size = storage.save(storage_key, data)

    doc = Document(
        tenant_id=tenant_id,
        name=name.strip(),
        category=category,
        document_type=document_type,
        version=version.strip(),
        effective_from=effective_from,
        effective_to=effective_to,
        storage_key=storage_key,
        file_name=Path(filename).name[:255],
        file_size=file_size,
        checksum=checksum,
        status="UPLOADED",
        is_active=True,
        is_published=False,
        created_by=user_id,
    )
    session.add(doc)
    await session.flush()

    job = IngestionJob(
        document_id=doc.id,
        tenant_id=tenant_id,
        stage="UPLOADED",
        status="PENDING",
    )
    session.add(job)
    await session.commit()
    await session.refresh(doc)
    await session.refresh(job)
    return doc, job


async def list_documents(
    session: AsyncSession,
    *,
    tenant_id: UUID,
    search: str | None = None,
    category: str | None = None,
    status: str | None = None,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[tuple[Document, int]], int]:
    filters = [Document.tenant_id == tenant_id]
    if search:
        pattern = f"%{search.strip()}%"
        filters.append(or_(Document.name.ilike(pattern), Document.file_name.ilike(pattern)))
    if category:
        filters.append(Document.category == category)
    if status:
        filters.append(Document.status == status)

    total = (
        await session.execute(select(func.count(Document.id)).where(*filters))
    ).scalar_one()

    chunk_count_subq = (
        select(
            DocumentChunk.document_id,
            func.count(DocumentChunk.id).label("chunk_count"),
        )
        .where(DocumentChunk.is_active.is_(True))
        .group_by(DocumentChunk.document_id)
        .subquery()
    )

    stmt = (
        select(Document, func.coalesce(chunk_count_subq.c.chunk_count, 0))
        .outerjoin(chunk_count_subq, Document.id == chunk_count_subq.c.document_id)
        .where(*filters)
        .order_by(Document.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    rows = (await session.execute(stmt)).all()
    return [(row[0], int(row[1])) for row in rows], int(total)


async def get_document_for_tenant(
    session: AsyncSession, tenant_id: UUID, document_id: UUID
) -> Document:
    result = await session.execute(
        select(Document).where(Document.id == document_id, Document.tenant_id == tenant_id)
    )
    doc = result.scalar_one_or_none()
    if doc is None:
        raise NotFoundError("Document not found", code="DOCUMENT_NOT_FOUND")
    return doc


async def update_document(
    session: AsyncSession, tenant_id: UUID, document_id: UUID, payload: DocumentUpdateRequest
) -> Document:
    doc = await get_document_for_tenant(session, tenant_id, document_id)
    data = payload.model_dump(exclude_unset=True)
    for field, value in data.items():
        setattr(doc, field, value)
    if data.get("status") == "ARCHIVED":
        doc.is_active = False
        doc.is_published = False
        await session.execute(
            update(DocumentChunk)
            .where(DocumentChunk.document_id == doc.id)
            .values(is_active=False)
        )
    await session.commit()
    await session.refresh(doc)
    return doc


async def publish_document(
    session: AsyncSession, tenant_id: UUID, document_id: UUID
) -> Document:
    doc = await get_document_for_tenant(session, tenant_id, document_id)
    if doc.status != "READY":
        raise ConflictError(
            f"Only READY documents can be published (current status: {doc.status})",
            code="DOCUMENT_NOT_READY",
        )
    doc.is_published = True
    doc.is_active = True
    await session.commit()
    await session.refresh(doc)
    return doc


async def queue_reprocess(
    session: AsyncSession, tenant_id: UUID, document_id: UUID
) -> IngestionJob:
    doc = await get_document_for_tenant(session, tenant_id, document_id)
    doc.status = "UPLOADED"
    job = IngestionJob(
        document_id=doc.id,
        tenant_id=tenant_id,
        stage="UPLOADED",
        status="PENDING",
    )
    session.add(job)
    await session.commit()
    await session.refresh(job)
    return job
