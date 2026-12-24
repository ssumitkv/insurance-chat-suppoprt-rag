from datetime import date, datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

UserRole = Literal["ADMIN", "CUSTOMER"]
DocumentCategory = Literal["HEALTH", "MOTOR", "LIFE", "TRAVEL", "GENERAL"]
DocumentType = Literal[
    "POLICY", "FAQ", "CLAIM_GUIDE", "EXCLUSIONS", "TERMS_AND_CONDITIONS", "GENERAL_KNOWLEDGE"
]
FeedbackRating = Literal["UP", "DOWN"]

# Allows standard email addresses as well as local development domains (e.g. .local)
EmailAddress = Annotated[
    str,
    Field(min_length=5, max_length=320, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$"),
]


class LoginRequest(BaseModel):
    email: EmailAddress
    password: str = Field(min_length=6, max_length=128)


class RegisterRequest(BaseModel):
    email: EmailAddress
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=2, max_length=200)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    tenant_id: UUID
    email: str
    full_name: str
    role: UserRole
    status: str
    created_at: datetime


class AuthTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class DocumentUploadResponse(BaseModel):
    document_id: UUID
    job_id: UUID
    status: str
    message: str


class DocumentUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=255)
    category: DocumentCategory | None = None
    document_type: DocumentType | None = None
    version: str | None = Field(default=None, min_length=1, max_length=64)
    effective_from: date | None = None
    effective_to: date | None = None
    is_active: bool | None = None
    status: Literal["ARCHIVED"] | None = None


class IngestionJobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    document_id: UUID
    stage: str
    status: str
    attempt_count: int
    error_message: str | None
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    tenant_id: UUID
    name: str
    category: str
    document_type: str
    version: str
    effective_from: date | None
    effective_to: date | None
    file_name: str
    file_size: int
    checksum: str
    status: str
    is_active: bool
    is_published: bool
    page_count: int | None
    chunk_count: int = 0
    created_by: UUID
    created_at: datetime
    updated_at: datetime


class DocumentDetailResponse(DocumentResponse):
    extracted_text: str | None = None
    jobs: list[IngestionJobResponse] = Field(default_factory=list)


class DocumentListResponse(BaseModel):
    items: list[DocumentResponse]
    total: int
    page: int
    page_size: int


class ChunkResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    document_id: UUID
    chunk_index: int
    page_number: int
    section_title: str | None
    content: str
    token_count: int
    content_hash: str
    is_active: bool
    created_at: datetime


class ChunkListResponse(BaseModel):
    items: list[ChunkResponse]
    total: int
    page: int
    page_size: int


class ConversationCreateRequest(BaseModel):
    title: str | None = Field(default="New conversation", max_length=255)
    selected_document_id: UUID | None = None


class ConversationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    tenant_id: UUID
    user_id: UUID
    title: str
    selected_document_id: UUID | None
    created_at: datetime
    updated_at: datetime


class MessageSourceResponse(BaseModel):
    source_id: str
    document_id: UUID
    document_name: str
    chunk_id: UUID
    page_number: int
    section_title: str | None
    relevance_score: float | None = None


class MessageResponse(BaseModel):
    id: UUID
    conversation_id: UUID
    role: str
    content: str
    status: str
    model_name: str | None = None
    retrieval_latency_ms: int | None = None
    generation_latency_ms: int | None = None
    sources: list[MessageSourceResponse] = Field(default_factory=list)
    feedback_rating: str | None = None
    created_at: datetime


class SendMessageRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    document_id: UUID | None = None
    client_message_id: str | None = Field(default=None, max_length=128)


class FeedbackRequest(BaseModel):
    rating: FeedbackRating
    comment: str | None = Field(default=None, max_length=1000)


class PlaygroundRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    document_id: UUID | None = None
    top_k: int = Field(default=8, ge=1, le=20)
    final_k: int = Field(default=5, ge=1, le=10)
    min_score: float = Field(default=0.65, ge=0.0, le=1.0)


class PlaygroundChunkResult(BaseModel):
    chunk_id: UUID
    document_id: UUID
    document_name: str
    policy_version: str
    page_number: int
    section_title: str | None
    content: str
    relevance_score: float


class PlaygroundRetrieveResponse(BaseModel):
    question: str
    rewritten_question: str
    chunks: list[PlaygroundChunkResult]
    context: str
    sources: list[MessageSourceResponse]
    sufficient_context: bool
    retrieval_latency_ms: int


class PlaygroundChatResponse(PlaygroundRetrieveResponse):
    answer: str
    generation_latency_ms: int


class DashboardStatsResponse(BaseModel):
    total_documents: int
    ready_documents: int
    processing_documents: int
    failed_documents: int
    published_documents: int
    total_chunks: int
    total_conversations: int
    recent_documents: list[DocumentResponse]
    recent_conversations: list[ConversationResponse]


class AnalyticsOverviewResponse(BaseModel):
    total_messages: int
    total_feedback_up: int
    total_feedback_down: int
    avg_retrieval_latency_ms: float | None
    avg_generation_latency_ms: float | None
    status_breakdown: dict[str, int]
    category_breakdown: dict[str, int]
