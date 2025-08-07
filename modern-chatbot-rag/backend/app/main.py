from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from typing import List, Dict, Any
import asyncio
import logging
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from .services.deepseek_service import DeepSeekService
from .services.groq_service import GroqService
from .services.cohere_service import CohereService
from .services.pinecone_service import PineconeService
from .models.chat_models import ChatRequest, ChatResponse, DocumentUpload

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Modern RAG Chatbot API",
    description="A production-ready RAG chatbot using DeepSeek, Cohere, and Pinecone",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
deepseek_service = None
groq_service = None
cohere_service = None
pinecone_service = None

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    global deepseek_service, groq_service, cohere_service, pinecone_service
    
    try:
        logger.info("🚀 Initializing services...")
        
        # Initialize services
        deepseek_service = DeepSeekService()
        groq_service = GroqService()
        cohere_service = CohereService()
        pinecone_service = PineconeService()
        
        # Test connections
        await deepseek_service.test_connection()
        await groq_service.test_connection()
        await cohere_service.test_connection()
        await pinecone_service.test_connection()
        
        logger.info("✅ All services initialized successfully!")
        
    except Exception as e:
        logger.error(f"❌ Failed to initialize services: {e}")
        raise e

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Modern RAG Chatbot API",
        "version": "1.0.0",
        "services": {
            "llm": "DeepSeek API",
            "embeddings": "Cohere",
            "vector_db": "Pinecone"
        },
        "status": "active"
    }

@app.get("/health")
async def health_check():
    """Comprehensive health check endpoint"""
    try:
        # Test all services
        health_status = {
            "status": "healthy",
            "services": {}
        }
        
        # Test DeepSeek
        try:
            await deepseek_service.test_connection()
            health_status["services"]["deepseek"] = "healthy"
        except Exception as e:
            health_status["services"]["deepseek"] = f"unhealthy: {str(e)}"
            health_status["status"] = "degraded"
        
        # Test Cohere
        try:
            await cohere_service.test_connection()
            health_status["services"]["cohere"] = "healthy"
        except Exception as e:
            health_status["services"]["cohere"] = f"unhealthy: {str(e)}"
            health_status["status"] = "degraded"
        
        # Test Pinecone
        try:
            await pinecone_service.test_connection()
            health_status["services"]["pinecone"] = "healthy"
        except Exception as e:
            health_status["services"]["pinecone"] = f"unhealthy: {str(e)}"
            health_status["status"] = "degraded"
        
        return health_status
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=500, detail="Health check failed")

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """Main chat endpoint for RAG-based conversations"""
    try:
        logger.info(f"Chat request received: {request.message[:100]}...")
        
        # Generate embedding for the user's message
        query_embedding = await cohere_service.get_query_embedding(request.message)
        
        # Search for relevant documents in Pinecone
        search_results = await pinecone_service.search_similar(
            embedding=query_embedding,
            top_k=request.context_limit or 5,
            namespace=request.namespace,
            similarity_threshold=request.similarity_threshold or 0.7
        )
        
        # Extract context from search results
        context_texts = [result["metadata"]["text"] for result in search_results if "metadata" in result and "text" in result["metadata"]]
        context = "\n\n".join(context_texts)
        
        # Generate response using DeepSeek (with Groq fallback)
        try:
            response = await deepseek_service.generate_response(
                message=request.message,
                context=context,
                conversation_history=request.conversation_history or []
            )
        except Exception as deepseek_error:
            logger.warning(f"DeepSeek failed, using Groq fallback: {deepseek_error}")
            response = await groq_service.generate_response(
                message=request.message,
                context=context,
                conversation_history=request.conversation_history or []
            )
        
        return ChatResponse(
            response=response,
            sources=search_results,
            context_used=len(context_texts) > 0
        )
        
    except Exception as e:
        logger.error(f"Chat endpoint error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to process chat request: {str(e)}")

@app.post("/upload-documents")
async def upload_documents(documents: List[DocumentUpload]):
    """Upload and index documents into Pinecone"""
    try:
        logger.info(f"Document upload request: {len(documents)} documents")
        
        indexed_count = 0
        for doc in documents:
            # Generate embedding for the document
            embedding = await cohere_service.get_document_embedding(doc.content)
            
            # Store in Pinecone
            await pinecone_service.upsert_document(
                doc_id=doc.id,
                embedding=embedding,
                metadata={
                    "text": doc.content,
                    "title": doc.title,
                    "source": doc.source or "uploaded"
                },
                namespace=doc.namespace
            )
            indexed_count += 1
        
        return {
            "message": f"Successfully indexed {indexed_count} documents",
            "indexed_count": indexed_count
        }
        
    except Exception as e:
        logger.error(f"Document upload error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to upload documents: {str(e)}")

@app.get("/stats")
async def get_stats():
    """Get system statistics"""
    try:
        pinecone_stats = await pinecone_service.get_index_stats()
        
        return {
            "vector_count": pinecone_stats.get("total_vector_count", 0),
            "namespaces": pinecone_stats.get("namespaces", {}),
            "services": {
                "deepseek": "connected",
                "cohere": "connected", 
                "pinecone": "connected"
            }
        }
        
    except Exception as e:
        logger.error(f"Stats error: {e}")
        raise HTTPException(status_code=500, detail="Failed to get stats")

@app.delete("/documents/{namespace}")
async def delete_namespace(namespace: str):
    """Delete all documents in a namespace"""
    try:
        await pinecone_service.delete_namespace(namespace)
        return {"message": f"Successfully deleted namespace: {namespace}"}
        
    except Exception as e:
        logger.error(f"Delete namespace error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to delete namespace: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 