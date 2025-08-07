import os
import asyncio
import httpx
import json
import logging
from typing import List, Dict, Any, Optional
from ..models.chat_models import ChatMessage

logger = logging.getLogger(__name__)

class DeepSeekService:
    """Service for interacting with DeepSeek API"""
    
    def __init__(self):
        self.api_key = os.getenv("DEEPSEEK_API_KEY")
        self.base_url = "https://api.deepseek.com/v1"
        self.model = "deepseek-chat"  # Main chat model
        self.max_tokens = 2048
        self.timeout = 30.0
        
        if not self.api_key:
            logger.warning("⚠️ DEEPSEEK_API_KEY not found in environment variables")
    
    async def test_connection(self) -> bool:
        """Test connection to DeepSeek API"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.base_url}/models",
                    headers={"Authorization": f"Bearer {self.api_key}"}
                )
                
                if response.status_code == 200:
                    logger.info("✅ DeepSeek API connection successful")
                    return True
                else:
                    logger.error(f"❌ DeepSeek API connection failed: {response.status_code}")
                    return False
                    
        except Exception as e:
            logger.error(f"❌ DeepSeek API test failed: {e}")
            return False
    
    async def generate_response(
        self, 
        message: str, 
        context: str = "", 
        conversation_history: List[ChatMessage] = None,
        temperature: float = 0.7
    ) -> str:
        """Generate response using DeepSeek API"""
        try:
            # Build conversation messages
            messages = []
            
            # System prompt
            system_prompt = self._build_system_prompt(context)
            messages.append({"role": "system", "content": system_prompt})
            
            # Add conversation history
            if conversation_history:
                for msg in conversation_history[-10:]:  # Last 10 messages
                    messages.append({
                        "role": msg.role,
                        "content": msg.content
                    })
            
            # Add current user message
            messages.append({"role": "user", "content": message})
            
            # Make API request
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": self.model,
                        "messages": messages,
                        "max_tokens": self.max_tokens,
                        "temperature": temperature,
                        "stream": False
                    }
                )
                
                if response.status_code == 200:
                    result = response.json()
                    generated_text = result["choices"][0]["message"]["content"]
                    logger.info(f"✅ DeepSeek response generated (length: {len(generated_text)})")
                    return generated_text
                else:
                    error_msg = f"DeepSeek API error: {response.status_code} - {response.text}"
                    logger.error(error_msg)
                    raise Exception(error_msg)
                    
        except Exception as e:
            logger.error(f"DeepSeek generation error: {e}")
            raise Exception(f"Failed to generate response: {str(e)}")
    
    async def generate_streaming_response(
        self, 
        message: str, 
        context: str = "", 
        conversation_history: List[ChatMessage] = None,
        temperature: float = 0.7
    ):
        """Generate streaming response using DeepSeek API"""
        try:
            # Build conversation messages
            messages = []
            
            # System prompt
            system_prompt = self._build_system_prompt(context)
            messages.append({"role": "system", "content": system_prompt})
            
            # Add conversation history
            if conversation_history:
                for msg in conversation_history[-10:]:
                    messages.append({
                        "role": msg.role,
                        "content": msg.content
                    })
            
            # Add current user message
            messages.append({"role": "user", "content": message})
            
            # Make streaming API request
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                async with client.stream(
                    "POST",
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": self.model,
                        "messages": messages,
                        "max_tokens": self.max_tokens,
                        "temperature": temperature,
                        "stream": True
                    }
                ) as response:
                    
                    if response.status_code == 200:
                        async for line in response.aiter_lines():
                            if line.startswith("data: "):
                                data = line[6:]  # Remove "data: " prefix
                                if data == "[DONE]":
                                    break
                                try:
                                    chunk = json.loads(data)
                                    if "choices" in chunk and len(chunk["choices"]) > 0:
                                        delta = chunk["choices"][0].get("delta", {})
                                        content = delta.get("content", "")
                                        if content:
                                            yield content
                                except json.JSONDecodeError:
                                    continue
                    else:
                        error_msg = f"DeepSeek streaming API error: {response.status_code}"
                        logger.error(error_msg)
                        raise Exception(error_msg)
                        
        except Exception as e:
            logger.error(f"DeepSeek streaming error: {e}")
            raise Exception(f"Failed to generate streaming response: {str(e)}")
    
    def _build_system_prompt(self, context: str) -> str:
        """Build system prompt with context"""
        base_prompt = """You are a helpful AI assistant. You provide accurate, informative, and helpful responses based on the given context and your knowledge.

Key guidelines:
- Be concise but comprehensive
- Use the provided context when relevant
- If you don't know something, say so
- Be helpful and professional
- Format your responses clearly"""

        if context:
            context_prompt = f"""

Here is relevant context information:
{context}

Please use this context to help answer the user's question when relevant."""
            return base_prompt + context_prompt
        
        return base_prompt
    
    async def get_available_models(self) -> List[Dict[str, Any]]:
        """Get list of available models from DeepSeek"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.base_url}/models",
                    headers={"Authorization": f"Bearer {self.api_key}"}
                )
                
                if response.status_code == 200:
                    return response.json()["data"]
                else:
                    logger.error(f"Failed to get models: {response.status_code}")
                    return []
                    
        except Exception as e:
            logger.error(f"Error getting models: {e}")
            return [] 