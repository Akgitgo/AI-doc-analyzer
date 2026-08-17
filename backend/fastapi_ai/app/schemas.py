from typing import Optional

from pydantic import BaseModel, Field


class ExtractResponse(BaseModel):
    text: str
    engine: str
    confidence: Optional[float] = None
    page_count: Optional[int] = None


class EmbedRequest(BaseModel):
    document_id: str
    project_id: str
    text: str


class EmbedResponse(BaseModel):
    document_id: str
    chunk_count: int
    vector_ids: list[str]


class ClassifyRequest(BaseModel):
    document_id: str
    text: str


class ClassifyResponse(BaseModel):
    label: str
    confidence: float
    scores: dict[str, float]


class EntitiesRequest(BaseModel):
    document_id: str
    text: str


class EntitySpan(BaseModel):
    label: str
    text: str
    start: int
    end: int
    confidence: Optional[float] = None


class EntitiesResponse(BaseModel):
    entities: list[EntitySpan]


class SummarizeRequest(BaseModel):
    document_id: str
    text: str


class SummarizeResponse(BaseModel):
    summary: str


class ChatRequest(BaseModel):
    project_id: str
    query: str
    top_k: int = Field(default=5, ge=1, le=20)


class SourceDocument(BaseModel):
    document_id: str
    chunk_text: str
    score: float


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceDocument]


class SearchRequest(BaseModel):
    project_id: str
    query: str
    top_k: int = Field(default=10, ge=1, le=50)


class SearchResult(BaseModel):
    document_id: str
    chunk_text: str
    score: float


class SearchResponse(BaseModel):
    results: list[SearchResult]
