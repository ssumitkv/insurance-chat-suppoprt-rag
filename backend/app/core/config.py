from functools import lru_cache
from typing import Literal

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_name: str = "InsureAI"
    app_env: Literal["development", "staging", "production", "test"] = "development"
    debug: bool = False
    api_prefix: str = "/api/v1"

    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/insureai"

    jwt_secret_key: str = "change-me-in-local-development"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 1440

    llm_provider: Literal["ollama", "openai", "bedrock", "gemini"] = "ollama"
    llm_model: str = "llama3.2"
    llm_base_url: str = "http://localhost:11434"
    llm_temperature: float = 0.0

    embedding_provider: Literal["ollama", "openai", "bedrock", "gemini"] = "ollama"
    embedding_model: str = "nomic-embed-text"
    embedding_base_url: str = "http://localhost:11434"
    embedding_dimension: int = 768
    embedding_batch_size: int = 32

    chunk_size: int = 800
    chunk_overlap: int = 120
    retrieval_top_k: int = 8
    retrieval_final_k: int = 5
    retrieval_min_score: float = 0.65

    max_context_tokens: int = 4000
    chat_history_limit: int = 6

    storage_provider: Literal["local", "s3"] = "local"
    local_storage_path: str = "./storage"
    max_upload_size_mb: int = 25

    worker_poll_interval_seconds: int = 2
    worker_max_attempts: int = 3
    worker_stale_job_seconds: int = 600

    cors_origins: str = "http://localhost:3000"

    @field_validator("chunk_overlap")
    @classmethod
    def validate_chunk_overlap(cls, v: int, info: object) -> int:
        if v < 0:
            raise ValueError("CHUNK_OVERLAP must be non-negative")
        return v

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def max_upload_size_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024

    @property
    def is_development(self) -> bool:
        return self.app_env == "development"


@lru_cache
def get_settings() -> Settings:
    return Settings()
