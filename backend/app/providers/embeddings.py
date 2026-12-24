from typing import Protocol

from langchain_core.embeddings import Embeddings
from langchain_ollama import OllamaEmbeddings

from app.core.config import Settings, get_settings
from app.core.exceptions import AppError


class EmbeddingDimensionError(AppError):
    def __init__(self, expected: int, actual: int, model: str) -> None:
        super().__init__(
            message=(
                f"Embedding dimension mismatch for model '{model}': "
                f"expected {expected}, got {actual}."
            ),
            code="EMBEDDING_DIMENSION_MISMATCH",
            status_code=500,
            details={"expected": expected, "actual": actual, "model": model},
        )


class EmbeddingProvider(Protocol):
    model_name: str
    dimension: int

    def get_embeddings_model(self) -> Embeddings: ...
    def validate_vectors(self, vectors: list[list[float]]) -> None: ...


class OllamaEmbeddingProvider:
    def __init__(self, model: str, base_url: str, dimension: int) -> None:
        self.model_name = model
        self.base_url = base_url
        self.dimension = dimension

    def get_embeddings_model(self) -> Embeddings:
        return OllamaEmbeddings(model=self.model_name, base_url=self.base_url)

    def validate_vectors(self, vectors: list[list[float]]) -> None:
        for vec in vectors:
            if len(vec) != self.dimension:
                raise EmbeddingDimensionError(
                    expected=self.dimension,
                    actual=len(vec),
                    model=self.model_name,
                )


class UnconfiguredCloudEmbeddingProvider:
    def __init__(self, provider_name: str, model: str, dimension: int) -> None:
        self.provider_name = provider_name
        self.model_name = model
        self.dimension = dimension

    def get_embeddings_model(self) -> Embeddings:
        raise NotImplementedError(
            f"Embedding provider '{self.provider_name}' is not configured in the MVP. "
            "Set EMBEDDING_PROVIDER=ollama to run locally."
        )

    def validate_vectors(self, vectors: list[list[float]]) -> None:
        for vec in vectors:
            if len(vec) != self.dimension:
                raise EmbeddingDimensionError(self.dimension, len(vec), self.model_name)


def validate_embedding_dimension(
    vectors: list[list[float]], expected_dimension: int, model_name: str
) -> None:
    for vec in vectors:
        if len(vec) != expected_dimension:
            raise EmbeddingDimensionError(expected_dimension, len(vec), model_name)


def get_embedding_provider(settings: Settings | None = None) -> EmbeddingProvider:
    cfg = settings or get_settings()
    if cfg.embedding_provider == "ollama":
        return OllamaEmbeddingProvider(
            model=cfg.embedding_model,
            base_url=cfg.embedding_base_url,
            dimension=cfg.embedding_dimension,
        )
    return UnconfiguredCloudEmbeddingProvider(
        provider_name=cfg.embedding_provider,
        model=cfg.embedding_model,
        dimension=cfg.embedding_dimension,
    )
