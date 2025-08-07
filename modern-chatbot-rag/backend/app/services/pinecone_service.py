import os
import asyncio
import httpx
import logging
from typing import List, Dict, Any, Optional
import uuid
import json

logger = logging.getLogger(__name__)

class PineconeService:
    """Service for interacting with Pinecone vector database"""
    
    def __init__(self):
        self.api_key = os.getenv("PINECONE_API_KEY")
        self.environment = os.getenv("PINECONE_ENVIRONMENT", "us-east-1-aws")
        self.index_name = os.getenv("PINECONE_INDEX_NAME", "chatbot-rag-index")
        self.dimension = int(os.getenv("PINECONE_DIMENSION", "1024"))  # Cohere embed-english-v3.0
        self.metric = "cosine"
        self.timeout = 30.0
        
        # Construct URLs
        self.control_plane_url = f"https://controller.{self.environment}.pinecone.io"
        self.index_host = os.getenv("PINECONE_INDEX_HOST")
        
        if not self.api_key:
            logger.warning("⚠️ PINECONE_API_KEY not found in environment variables")
        
        if not self.index_host:
            # Construct default index host
            self.index_host = f"https://{self.index_name}-{os.getenv('PINECONE_PROJECT_ID', 'default')}.svc.{self.environment}.pinecone.io"
            logger.info(f"Using constructed index host: {self.index_host}")
    
    async def test_connection(self) -> bool:
        """Test connection to Pinecone"""
        try:
            # Try to describe the index
            index_info = await self.describe_index()
            if index_info:
                logger.info("✅ Pinecone connection successful")
                return True
            else:
                logger.error("❌ Pinecone connection failed: could not describe index")
                return False
                
        except Exception as e:
            logger.error(f"❌ Pinecone test failed: {e}")
            return False
    
    async def create_index_if_not_exists(self) -> bool:
        """Create index if it doesn't exist"""
        try:
            # Check if index exists
            existing_indexes = await self.list_indexes()
            
            if self.index_name in existing_indexes:
                logger.info(f"✅ Index '{self.index_name}' already exists")
                return True
            
            # Create new index
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.control_plane_url}/databases",
                    headers={
                        "Api-Key": self.api_key,
                        "Content-Type": "application/json"
                    },
                    json={
                        "name": self.index_name,
                        "dimension": self.dimension,
                        "metric": self.metric,
                        "pods": 1,
                        "replicas": 1,
                        "pod_type": "p1.x1"  # Free tier pod type
                    }
                )
                
                if response.status_code in [200, 201]:
                    logger.info(f"✅ Index '{self.index_name}' created successfully")
                    
                    # Wait for index to be ready
                    await self._wait_for_index_ready()
                    return True
                else:
                    error_msg = f"Failed to create index: {response.status_code} - {response.text}"
                    logger.error(error_msg)
                    return False
                    
        except Exception as e:
            logger.error(f"Error creating index: {e}")
            return False
    
    async def list_indexes(self) -> List[str]:
        """List all indexes"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.control_plane_url}/databases",
                    headers={"Api-Key": self.api_key}
                )
                
                if response.status_code == 200:
                    indexes = response.json()
                    return [idx["name"] for idx in indexes]
                else:
                    logger.error(f"Failed to list indexes: {response.status_code}")
                    return []
                    
        except Exception as e:
            logger.error(f"Error listing indexes: {e}")
            return []
    
    async def describe_index(self) -> Optional[Dict[str, Any]]:
        """Get index information"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.control_plane_url}/databases/{self.index_name}",
                    headers={"Api-Key": self.api_key}
                )
                
                if response.status_code == 200:
                    return response.json()
                else:
                    logger.error(f"Failed to describe index: {response.status_code}")
                    return None
                    
        except Exception as e:
            logger.error(f"Error describing index: {e}")
            return None
    
    async def upsert_document(
        self,
        doc_id: str,
        embedding: List[float],
        metadata: Dict[str, Any],
        namespace: str = "default"
    ) -> bool:
        """Insert or update a document in the index"""
        try:
            vector_data = {
                "vectors": [{
                    "id": doc_id,
                    "values": embedding,
                    "metadata": metadata
                }],
                "namespace": namespace
            }
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.index_host}/vectors/upsert",
                    headers={
                        "Api-Key": self.api_key,
                        "Content-Type": "application/json"
                    },
                    json=vector_data
                )
                
                if response.status_code == 200:
                    result = response.json()
                    upserted_count = result.get("upsertedCount", 0)
                    logger.info(f"✅ Document upserted: {doc_id} (count: {upserted_count})")
                    return True
                else:
                    error_msg = f"Failed to upsert document: {response.status_code} - {response.text}"
                    logger.error(error_msg)
                    return False
                    
        except Exception as e:
            logger.error(f"Error upserting document: {e}")
            return False
    
    async def upsert_documents_batch(
        self,
        documents: List[Dict[str, Any]],
        namespace: str = "default",
        batch_size: int = 100
    ) -> int:
        """Upsert multiple documents in batches"""
        try:
            total_upserted = 0
            
            for i in range(0, len(documents), batch_size):
                batch = documents[i:i + batch_size]
                
                vectors = []
                for doc in batch:
                    vectors.append({
                        "id": doc["id"],
                        "values": doc["embedding"],
                        "metadata": doc.get("metadata", {})
                    })
                
                vector_data = {
                    "vectors": vectors,
                    "namespace": namespace
                }
                
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    response = await client.post(
                        f"{self.index_host}/vectors/upsert",
                        headers={
                            "Api-Key": self.api_key,
                            "Content-Type": "application/json"
                        },
                        json=vector_data
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        batch_count = result.get("upsertedCount", 0)
                        total_upserted += batch_count
                        logger.info(f"✅ Batch upserted: {batch_count} documents")
                    else:
                        logger.error(f"Failed to upsert batch: {response.status_code}")
                        break
            
            logger.info(f"✅ Total documents upserted: {total_upserted}")
            return total_upserted
            
        except Exception as e:
            logger.error(f"Error batch upserting: {e}")
            return 0
    
    async def search_similar(
        self,
        embedding: List[float],
        top_k: int = 5,
        namespace: str = "default",
        filter_dict: Optional[Dict[str, Any]] = None,
        include_metadata: bool = True,
        similarity_threshold: float = 0.7
    ) -> List[Dict[str, Any]]:
        """Search for similar vectors"""
        try:
            query_data = {
                "vector": embedding,
                "topK": top_k,
                "namespace": namespace,
                "includeMetadata": include_metadata,
                "includeValues": False
            }
            
            if filter_dict:
                query_data["filter"] = filter_dict
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.index_host}/query",
                    headers={
                        "Api-Key": self.api_key,
                        "Content-Type": "application/json"
                    },
                    json=query_data
                )
                
                if response.status_code == 200:
                    result = response.json()
                    matches = result.get("matches", [])
                    
                    # Format results and apply similarity threshold
                    formatted_results = []
                    for match in matches:
                        # Apply similarity threshold filter
                        if match["score"] >= similarity_threshold:
                            formatted_results.append({
                                "id": match["id"],
                                "score": match["score"],
                                "metadata": match.get("metadata", {})
                            })
                    
                    logger.info(f"✅ Search completed: {len(formatted_results)} results (threshold: {similarity_threshold})")
                    return formatted_results
                else:
                    error_msg = f"Search failed: {response.status_code} - {response.text}"
                    logger.error(error_msg)
                    return []
                    
        except Exception as e:
            logger.error(f"Error searching vectors: {e}")
            return []
    
    async def delete_documents(
        self,
        doc_ids: List[str],
        namespace: str = "default"
    ) -> bool:
        """Delete documents by IDs"""
        try:
            delete_data = {
                "ids": doc_ids,
                "namespace": namespace
            }
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.index_host}/vectors/delete",
                    headers={
                        "Api-Key": self.api_key,
                        "Content-Type": "application/json"
                    },
                    json=delete_data
                )
                
                if response.status_code == 200:
                    logger.info(f"✅ Deleted {len(doc_ids)} documents")
                    return True
                else:
                    logger.error(f"Failed to delete documents: {response.status_code}")
                    return False
                    
        except Exception as e:
            logger.error(f"Error deleting documents: {e}")
            return False
    
    async def delete_namespace(self, namespace: str) -> bool:
        """Delete all vectors in a namespace"""
        try:
            delete_data = {
                "deleteAll": True,
                "namespace": namespace
            }
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.index_host}/vectors/delete",
                    headers={
                        "Api-Key": self.api_key,
                        "Content-Type": "application/json"
                    },
                    json=delete_data
                )
                
                if response.status_code == 200:
                    logger.info(f"✅ Deleted namespace: {namespace}")
                    return True
                else:
                    logger.error(f"Failed to delete namespace: {response.status_code}")
                    return False
                    
        except Exception as e:
            logger.error(f"Error deleting namespace: {e}")
            return False
    
    async def get_index_stats(self) -> Dict[str, Any]:
        """Get index statistics"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.index_host}/describe_index_stats",
                    headers={
                        "Api-Key": self.api_key,
                        "Content-Type": "application/json"
                    },
                    json={}
                )
                
                if response.status_code == 200:
                    stats = response.json()
                    logger.info("✅ Retrieved index statistics")
                    return stats
                else:
                    logger.error(f"Failed to get stats: {response.status_code}")
                    return {}
                    
        except Exception as e:
            logger.error(f"Error getting index stats: {e}")
            return {}
    
    async def _wait_for_index_ready(self, max_wait_time: int = 300) -> bool:
        """Wait for index to be ready after creation"""
        try:
            wait_time = 0
            while wait_time < max_wait_time:
                index_info = await self.describe_index()
                if index_info and index_info.get("status", {}).get("ready", False):
                    logger.info("✅ Index is ready")
                    return True
                
                logger.info("⏳ Waiting for index to be ready...")
                await asyncio.sleep(10)
                wait_time += 10
            
            logger.error("❌ Timeout waiting for index to be ready")
            return False
            
        except Exception as e:
            logger.error(f"Error waiting for index: {e}")
            return False
    
    def generate_doc_id(self, content: str = None) -> str:
        """Generate a unique document ID"""
        if content:
            # Use content hash for consistent IDs
            import hashlib
            return hashlib.md5(content.encode()).hexdigest()
        else:
            # Use random UUID
            return str(uuid.uuid4()) 