from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class ChatMessage(BaseModel):
    """Individual chat message in conversation history"""
    role: str = Field(..., description="Role: 'user' or 'assistant'")
    content: str = Field(..., description="Message content")
    timestamp: Optional[datetime] = Field(default_factory=datetime.now)

class ChatRequest(BaseModel):
    """Request model for chat endpoint"""
    message: str = Field(..., min_length=1, max_length=2000, description="User's message")
    conversation_history: Optional[List[ChatMessage]] = Field(default=[], description="Previous conversation messages")
    namespace: Optional[str] = Field(default="default", description="Pinecone namespace to search")
    context_limit: Optional[int] = Field(default=5, ge=1, le=20, description="Maximum number of context documents to retrieve")
    temperature: Optional[float] = Field(default=0.7, ge=0.0, le=2.0, description="Response creativity (0=deterministic, 2=very creative)")
    similarity_threshold: Optional[float] = Field(default=0.7, ge=0.0, le=1.0, description="Minimum similarity score for context documents (0=any match, 1=exact match)")

class SourceDocument(BaseModel):
    """Source document from vector search"""
    id: str = Field(..., description="Document ID")
    score: float = Field(..., description="Similarity score")
    metadata: Dict[str, Any] = Field(..., description="Document metadata")

class ChatResponse(BaseModel):
    """Response model for chat endpoint"""
    response: str = Field(..., description="Generated response")
    sources: List[SourceDocument] = Field(default=[], description="Source documents used for context")
    context_used: bool = Field(..., description="Whether context documents were found and used")
    processing_time: Optional[float] = Field(default=None, description="Response processing time in seconds")

class DocumentUpload(BaseModel):
    """Model for document upload"""
    id: str = Field(..., description="Unique document identifier")
    title: str = Field(..., min_length=1, max_length=200, description="Document title")
    content: str = Field(..., min_length=10, description="Document content to be indexed")
    source: Optional[str] = Field(default="uploaded", description="Document source")
    namespace: Optional[str] = Field(default="default", description="Pinecone namespace")
    metadata: Optional[Dict[str, Any]] = Field(default={}, description="Additional metadata")

class DocumentChunk(BaseModel):
    """Model for document chunks (for large documents)"""
    chunk_id: str = Field(..., description="Unique chunk identifier")
    document_id: str = Field(..., description="Parent document ID")
    content: str = Field(..., description="Chunk content")
    chunk_index: int = Field(..., ge=0, description="Chunk sequence number")
    total_chunks: int = Field(..., ge=1, description="Total number of chunks in document")

class IndexStats(BaseModel):
    """Model for index statistics"""
    total_vectors: int = Field(..., description="Total number of vectors in index")
    dimension: int = Field(..., description="Vector dimension")
    namespaces: Dict[str, int] = Field(..., description="Vector count per namespace")
    index_fullness: float = Field(..., description="Index capacity utilization (0.0-1.0)")

class ApiStatus(BaseModel):
    """API status model"""
    status: str = Field(..., description="Overall system status")
    version: str = Field(..., description="API version")
    services: Dict[str, str] = Field(..., description="Individual service statuses")
    uptime: Optional[float] = Field(default=None, description="System uptime in seconds")

class ErrorResponse(BaseModel):
    """Error response model"""
    error: str = Field(..., description="Error message")
    error_code: Optional[str] = Field(default=None, description="Specific error code")
    details: Optional[Dict[str, Any]] = Field(default={}, description="Additional error details")
    timestamp: datetime = Field(default_factory=datetime.now, description="Error timestamp") 