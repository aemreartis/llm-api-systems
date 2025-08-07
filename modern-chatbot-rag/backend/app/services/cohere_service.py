import os
import asyncio
import httpx
import logging
from typing import List, Dict, Any, Optional
import numpy as np

logger = logging.getLogger(__name__)

class CohereService:
    """Service for interacting with Cohere API for embeddings"""
    
    def __init__(self):
        self.api_key = os.getenv("COHERE_API_KEY")
        self.base_url = "https://api.cohere.ai/v1"
        self.model = os.getenv("COHERE_EMBEDDING_MODEL", "embed-english-v3.0")  # Latest embedding model
        self.input_type = "search_document"  # For indexing documents
        self.timeout = 30.0
        self.max_batch_size = 96  # Cohere's batch limit
        
        if not self.api_key:
            logger.warning("⚠️ COHERE_API_KEY not found in environment variables")
    
    async def test_connection(self) -> bool:
        """Test connection to Cohere API"""
        try:
            # Test with a simple embedding request
            test_result = await self.get_embedding("test connection")
            if test_result is not None and len(test_result) > 0:
                logger.info("✅ Cohere API connection successful")
                return True
            else:
                logger.error("❌ Cohere API connection failed: empty response")
                return False
                
        except Exception as e:
            logger.error(f"❌ Cohere API test failed: {e}")
            return False
    
    async def get_embedding(self, text: str, input_type: str = None) -> List[float]:
        """Get embedding for a single text"""
        try:
            if not text or not text.strip():
                raise ValueError("Text cannot be empty")
            
            # Use provided input_type or default
            request_input_type = input_type or self.input_type
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/embed",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "texts": [text],
                        "model": self.model,
                        "input_type": request_input_type
                    }
                )
                
                if response.status_code == 200:
                    result = response.json()
                    embedding = result["embeddings"][0]
                    logger.info(f"✅ Cohere embedding generated (dimension: {len(embedding)})")
                    return embedding
                else:
                    error_msg = f"Cohere API error: {response.status_code} - {response.text}"
                    logger.error(error_msg)
                    raise Exception(error_msg)
                    
        except Exception as e:
            logger.error(f"Cohere embedding error: {e}")
            raise Exception(f"Failed to generate embedding: {str(e)}")
    
    async def get_embeddings_batch(
        self, 
        texts: List[str], 
        input_type: str = None
    ) -> List[List[float]]:
        """Get embeddings for multiple texts in batch"""
        try:
            if not texts:
                return []
            
            # Filter out empty texts
            valid_texts = [text.strip() for text in texts if text and text.strip()]
            if not valid_texts:
                raise ValueError("No valid texts provided")
            
            # Use provided input_type or default
            request_input_type = input_type or self.input_type
            
            # Process in batches if needed
            all_embeddings = []
            for i in range(0, len(valid_texts), self.max_batch_size):
                batch = valid_texts[i:i + self.max_batch_size]
                
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    response = await client.post(
                        f"{self.base_url}/embed",
                        headers={
                            "Authorization": f"Bearer {self.api_key}",
                            "Content-Type": "application/json"
                        },
                        json={
                            "texts": batch,
                            "model": self.model,
                            "input_type": request_input_type
                        }
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        batch_embeddings = result["embeddings"]
                        all_embeddings.extend(batch_embeddings)
                        logger.info(f"✅ Cohere batch embeddings generated ({len(batch)} texts)")
                    else:
                        error_msg = f"Cohere batch API error: {response.status_code} - {response.text}"
                        logger.error(error_msg)
                        raise Exception(error_msg)
            
            return all_embeddings
                    
        except Exception as e:
            logger.error(f"Cohere batch embedding error: {e}")
            raise Exception(f"Failed to generate batch embeddings: {str(e)}")
    
    async def get_query_embedding(self, query: str) -> List[float]:
        """Get embedding for a search query (optimized input type)"""
        return await self.get_embedding(query, input_type="search_query")
    
    async def get_document_embedding(self, document: str) -> List[float]:
        """Get embedding for a document (optimized input type)"""
        return await self.get_embedding(document, input_type="search_document")
    
    async def get_similarity_score(
        self, 
        text1: str, 
        text2: str
    ) -> float:
        """Calculate similarity between two texts"""
        try:
            # Get embeddings for both texts
            embedding1 = await self.get_embedding(text1)
            embedding2 = await self.get_embedding(text2)
            
            # Calculate cosine similarity
            vec1 = np.array(embedding1)
            vec2 = np.array(embedding2)
            
            dot_product = np.dot(vec1, vec2)
            magnitude1 = np.linalg.norm(vec1)
            magnitude2 = np.linalg.norm(vec2)
            
            similarity = dot_product / (magnitude1 * magnitude2)
            
            logger.info(f"✅ Similarity calculated: {similarity:.4f}")
            return float(similarity)
            
        except Exception as e:
            logger.error(f"Similarity calculation error: {e}")
            raise Exception(f"Failed to calculate similarity: {str(e)}")
    
    async def get_model_info(self) -> Dict[str, Any]:
        """Get information about the current embedding model"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.base_url}/models",
                    headers={"Authorization": f"Bearer {self.api_key}"}
                )
                
                if response.status_code == 200:
                    models = response.json()["models"]
                    current_model = next(
                        (model for model in models if model["name"] == self.model), 
                        None
                    )
                    
                    if current_model:
                        return {
                            "name": current_model["name"],
                            "type": current_model.get("type", "embed"),
                            "max_input_length": current_model.get("max_input_length", "unknown"),
                            "embedding_dimension": current_model.get("embedding_dimension", "unknown")
                        }
                    else:
                        return {"name": self.model, "info": "Model details not available"}
                else:
                    logger.error(f"Failed to get model info: {response.status_code}")
                    return {"error": "Failed to retrieve model information"}
                    
        except Exception as e:
            logger.error(f"Error getting model info: {e}")
            return {"error": str(e)}
    
    def get_embedding_dimension(self) -> int:
        """Get the dimension of embeddings for the current model"""
        # Cohere embed-english-v3.0 has 1024 dimensions
        model_dimensions = {
            "embed-english-v3.0": 1024,
            "embed-english-light-v3.0": 384,
            "embed-multilingual-v3.0": 1024,
            "embed-multilingual-light-v3.0": 384
        }
        
        return model_dimensions.get(self.model, 1024)  # Default to 1024
    
    async def chunk_and_embed_document(
        self, 
        document: str, 
        chunk_size: int = 1000, 
        chunk_overlap: int = 200
    ) -> List[Dict[str, Any]]:
        """Split document into chunks and generate embeddings"""
        try:
            # Simple chunking strategy
            chunks = []
            words = document.split()
            
            for i in range(0, len(words), chunk_size - chunk_overlap):
                chunk_words = words[i:i + chunk_size]
                chunk_text = " ".join(chunk_words)
                
                if chunk_text.strip():
                    chunks.append({
                        "text": chunk_text,
                        "start_index": i,
                        "word_count": len(chunk_words)
                    })
            
            # Generate embeddings for all chunks
            chunk_texts = [chunk["text"] for chunk in chunks]
            embeddings = await self.get_embeddings_batch(chunk_texts, "search_document")
            
            # Combine chunks with their embeddings
            result = []
            for chunk, embedding in zip(chunks, embeddings):
                result.append({
                    "text": chunk["text"],
                    "embedding": embedding,
                    "start_index": chunk["start_index"],
                    "word_count": chunk["word_count"]
                })
            
            logger.info(f"✅ Document chunked into {len(result)} pieces with embeddings")
            return result
            
        except Exception as e:
            logger.error(f"Document chunking error: {e}")
            raise Exception(f"Failed to chunk and embed document: {str(e)}") 