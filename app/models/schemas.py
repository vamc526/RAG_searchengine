"""Pydantic schemas for API requests and responses"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


class DocumentMetadata(BaseModel):
    """Metadata for a document"""
    title: Optional[str] = None
    author: Optional[str] = None
    source: Optional[str] = None
    file_type: Optional[str] = None
    file_size: Optional[int] = None
    created_at: Optional[datetime] = None
    custom_fields: Optional[Dict[str, Any]] = None


class IngestRequest(BaseModel):
    """Request model for file ingestion"""
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)


class IngestResponse(BaseModel):
    """Response model for file ingestion"""
    document_id: str
    status: str
    message: str
    chunks_processed: int
    metadata: DocumentMetadata


class SearchRequest(BaseModel):
    """Request model for search"""
    query: str = Field(..., description="Search query")
    top_k: int = Field(default=5, ge=1, le=100, description="Number of results to return")
    filter_metadata: Optional[Dict[str, Any]] = Field(default=None, description="Metadata filters")
    min_score: Optional[float] = Field(default=0.0, ge=0.0, le=1.0, description="Minimum similarity score")


class SearchResult(BaseModel):
    """Single search result"""
    document_id: str
    chunk_id: str
    content: str
    score: float
    metadata: Dict[str, Any]


class SearchResponse(BaseModel):
    """Response model for search"""
    query: str
    results: List[SearchResult]
    total_results: int
    search_time_ms: float


class DocumentInfo(BaseModel):
    """Document information"""
    document_id: str
    metadata: DocumentMetadata
    chunks_count: int
    created_at: datetime


class DocumentsResponse(BaseModel):
    """Response model for listing documents"""
    documents: List[DocumentInfo]
    total: int
