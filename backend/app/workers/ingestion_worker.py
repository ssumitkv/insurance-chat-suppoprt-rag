import asyncio
import logging
import signal
from datetime import UTC, datetime, timedelta

from sqlalchemy import select, update

from app.core.config import get_settings
from app.core.logging import configure_logging
from app.db.session import AsyncSessionLocal
from app.ingestion.processor import IngestionProcessor
from app.models.document import Document
from app.models.ingestion_job import IngestionJob
from app.providers.embeddings import get_embedding_provider
from app.providers.storage import get_storage_provider

logger = logging.getLogger(__name__)
_shutdown_event = asyncio.Event()


def _handle_signal() -> None:
    logger.info("Shutdown signal received; stopping ingestion worker after current job.")
    _shutdown_event.set()


async def recover_stale_jobs() -> int:
    settings = get_settings()
    cutoff = datetime.now(UTC) - timedelta(seconds=settings.worker_stale_job_seconds)
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            update(IngestionJob)
            .where(
                IngestionJob.status == "RUNNING",
                IngestionJob.started_at < cutoff,
                IngestionJob.attempt_count < settings.worker_max_attempts,
            )
            .values(status="PENDING", stage="UPLOADED", error_message="Recovered stale job")
        )
        await session.commit()
        return result.rowcount or 0


async def claim_next_job() -> tuple[IngestionJob, Document] | None:
    settings = get_settings()
    async with AsyncSessionLocal() as session:
        stmt = (
            select(IngestionJob)
            .where(
                IngestionJob.status == "PENDING",
                IngestionJob.attempt_count < settings.worker_max_attempts,
            )
            .order_by(IngestionJob.created_at.asc())
            .limit(1)
            .with_for_update(skip_locked=True)
        )
        result = await session.execute(stmt)
        job = result.scalar_one_or_none()
        if job is None:
            return None

        doc = await session.get(Document, job.document_id)
        if doc is None:
            job.status = "FAILED"
            job.error_message = "Associated document not found"
            job.completed_at = datetime.now(UTC)
            await session.commit()
            return None

        job.status = "RUNNING"
        job.attempt_count += 1
        job.started_at = datetime.now(UTC)
        await session.commit()
        await session.refresh(job)
        await session.refresh(doc)
        return job, doc


async def run_worker() -> None:
    settings = get_settings()
    configure_logging("DEBUG" if settings.debug else "INFO")
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, _handle_signal)
        except NotImplementedError:
            pass

    storage = get_storage_provider(settings)
    embeddings = get_embedding_provider(settings)
    processor = IngestionProcessor(storage_provider=storage, embedding_provider=embeddings)

    recovered = await recover_stale_jobs()
    if recovered:
        logger.info("Recovered stale ingestion jobs", extra={"extra": {"count": recovered}})

    logger.info(
        "InsureAI ingestion worker started",
        extra={"extra": {"poll_interval": settings.worker_poll_interval_seconds}},
    )

    while not _shutdown_event.is_set():
        claimed = await claim_next_job()
        if claimed is None:
            try:
                await asyncio.wait_for(
                    _shutdown_event.wait(), timeout=settings.worker_poll_interval_seconds
                )
            except TimeoutError:
                pass
            continue

        job, doc = claimed
        async with AsyncSessionLocal() as session:
            fresh_job = await session.get(IngestionJob, job.id)
            fresh_doc = await session.get(Document, doc.id)
            if fresh_job is None or fresh_doc is None:
                continue
            try:
                await processor.process_job(session, fresh_job, fresh_doc)
            except Exception:
                # Failure already persisted by processor; continue polling next job
                continue

    logger.info("InsureAI ingestion worker stopped cleanly.")


if __name__ == "__main__":
    asyncio.run(run_worker())
