export type UserRole = "ADMIN" | "CUSTOMER";

export type DocumentCategory = "HEALTH" | "MOTOR" | "LIFE" | "TRAVEL" | "GENERAL";

export type DocumentType =
  | "POLICY"
  | "FAQ"
  | "CLAIM_GUIDE"
  | "EXCLUSIONS"
  | "TERMS_AND_CONDITIONS"
  | "GENERAL_KNOWLEDGE";

export type DocumentStatus =
  | "UPLOADED"
  | "EXTRACTING"
  | "CHUNKING"
  | "EMBEDDING"
  | "INDEXING"
  | "READY"
  | "FAILED"
  | "ARCHIVED";

export type FeedbackRating = "UP" | "DOWN";

export type StreamStage = "REWRITING_QUERY" | "RETRIEVING" | "GENERATING";

export interface User {
  id: string;
  tenant_id: string;
  email: string;
  full_name: string;
  role: UserRole;
  status: string;
  created_at: string;
}

export interface AuthTokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface DocumentItem {
  id: string;
  tenant_id: string;
  name: string;
  category: DocumentCategory;
  document_type: DocumentType;
  version: string;
  effective_from: string | null;
  effective_to: string | null;
  file_name: string;
  file_size: number;
  checksum: string;
  status: DocumentStatus;
  is_active: boolean;
  is_published: boolean;
  page_count: number | null;
  chunk_count: number;
  created_by: string;
  created_at: string;
  updated_at: string;
}

export interface IngestionJob {
  id: string;
  document_id: string;
  stage: string;
  status: string;
  attempt_count: number;
  error_message: string | null;
  started_at: string | null;
  completed_at: string | null;
  created_at: string;
}

export interface DocumentDetail extends DocumentItem {
  extracted_text: string | null;
  jobs: IngestionJob[];
}

export interface DocumentListResponse {
  items: DocumentItem[];
  total: number;
  page: number;
  page_size: number;
}

export interface ChunkItem {
  id: string;
  document_id: string;
  chunk_index: number;
  page_number: number;
  section_title: string | null;
  content: string;
  token_count: number;
  content_hash: string;
  is_active: boolean;
  created_at: string;
}

export interface ChunkListResponse {
  items: ChunkItem[];
  total: number;
  page: number;
  page_size: number;
}

export interface Conversation {
  id: string;
  tenant_id: string;
  user_id: string;
  title: string;
  selected_document_id: string | null;
  created_at: string;
  updated_at: string;
}

export interface MessageSource {
  source_id: string;
  document_id: string;
  document_name: string;
  chunk_id: string;
  page_number: number;
  section_title: string | null;
  relevance_score?: number | null;
}

export interface ChatMessage {
  id: string;
  conversation_id: string;
  role: "USER" | "ASSISTANT" | "SYSTEM";
  content: string;
  status: string;
  model_name?: string | null;
  retrieval_latency_ms?: number | null;
  generation_latency_ms?: number | null;
  sources: MessageSource[];
  feedback_rating?: FeedbackRating | null;
  created_at: string;
}

export interface PlaygroundChunkResult {
  chunk_id: string;
  document_id: string;
  document_name: string;
  policy_version: string;
  page_number: number;
  section_title: string | null;
  content: string;
  relevance_score: number;
}

export interface PlaygroundRetrieveResponse {
  question: string;
  rewritten_question: string;
  chunks: PlaygroundChunkResult[];
  context: string;
  sources: MessageSource[];
  sufficient_context: boolean;
  retrieval_latency_ms: number;
}

export interface PlaygroundChatResponse extends PlaygroundRetrieveResponse {
  answer: string;
  generation_latency_ms: number;
}

export interface DashboardStats {
  total_documents: number;
  ready_documents: number;
  processing_documents: number;
  failed_documents: number;
  published_documents: number;
  total_chunks: number;
  total_conversations: number;
  recent_documents: DocumentItem[];
  recent_conversations: Conversation[];
}

export interface AnalyticsOverview {
  total_messages: number;
  total_feedback_up: number;
  total_feedback_down: number;
  avg_retrieval_latency_ms: number | null;
  avg_generation_latency_ms: number | null;
  status_breakdown: Record<string, number>;
  category_breakdown: Record<string, number>;
}
