from pathlib import Path
from typing import Protocol
from uuid import UUID, uuid4

from app.core.config import Settings, get_settings
from app.core.exceptions import NotFoundError, ValidationAppError


class StorageProvider(Protocol):
    def generate_key(self, tenant_id: UUID, extension: str = ".pdf") -> str: ...
    def save(self, storage_key: str, data: bytes) -> int: ...
    def read(self, storage_key: str) -> bytes: ...
    def delete(self, storage_key: str) -> None: ...
    def exists(self, storage_key: str) -> bool: ...
    def resolve_path(self, storage_key: str) -> Path: ...


class LocalStorageProvider:
    """Safe local filesystem storage with path traversal prevention."""

    def __init__(self, base_path: str | Path) -> None:
        self.base_path = Path(base_path).resolve()
        self.base_path.mkdir(parents=True, exist_ok=True)

    def generate_key(self, tenant_id: UUID, extension: str = ".pdf") -> str:
        safe_ext = extension.lower() if extension.startswith(".") else f".{extension.lower()}"
        if safe_ext != ".pdf":
            raise ValidationAppError("Only .pdf storage extension is supported", code="INVALID_EXT")
        return f"{tenant_id}/{uuid4().hex}{safe_ext}"

    def resolve_path(self, storage_key: str) -> Path:
        if ".." in Path(storage_key).parts or storage_key.startswith("/"):
            raise ValidationAppError("Invalid storage key", code="INVALID_STORAGE_KEY")
        target = (self.base_path / storage_key).resolve()
        if not target.is_relative_to(self.base_path):
            raise ValidationAppError("Storage path escape detected", code="INVALID_STORAGE_KEY")
        return target

    def save(self, storage_key: str, data: bytes) -> int:
        target = self.resolve_path(storage_key)
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = target.with_suffix(".tmp")
        tmp_path.write_bytes(data)
        tmp_path.replace(target)
        return len(data)

    def read(self, storage_key: str) -> bytes:
        target = self.resolve_path(storage_key)
        if not target.is_file():
            raise NotFoundError("Stored document file not found", code="FILE_NOT_FOUND")
        return target.read_bytes()

    def delete(self, storage_key: str) -> None:
        target = self.resolve_path(storage_key)
        if target.is_file():
            target.unlink()

    def exists(self, storage_key: str) -> bool:
        return self.resolve_path(storage_key).is_file()


class S3StorageProviderStub:
    """Extension stub for future AWS S3 storage adapter."""

    def __init__(self) -> None:
        raise NotImplementedError(
            "S3 storage provider is not configured in the MVP. Set STORAGE_PROVIDER=local."
        )


def get_storage_provider(settings: Settings | None = None) -> StorageProvider:
    cfg = settings or get_settings()
    if cfg.storage_provider == "local":
        return LocalStorageProvider(cfg.local_storage_path)
    S3StorageProviderStub()
    raise AssertionError("Unreachable")
