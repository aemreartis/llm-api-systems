import os
import asyncio
import httpx
import json
import logging
from typing import List, Dict, Any, Optional
from ..models.chat_models import ChatMessage

logger = logging.getLogger(__name__)

class GroqService:
    """Service for interacting with Groq API as a free alternative to DeepSeek"""
    
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY", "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")  # Free key from original project
        self.base_url = "https://api.groq.com/openai/v1"
        self.model = "llama-3.1-8b-instant"  # Free fast model
        self.max_tokens = 2048
        self.timeout = 30.0
        
        if not self.api_key:
            logger.warning("⚠️ GROQ_API_KEY not found in environment variables")
    
    async def test_connection(self) -> bool:
        """Test connection to Groq API"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.base_url}/models",
                    headers={"Authorization": f"Bearer {self.api_key}"}
                )
                
                if response.status_code == 200:
                    logger.info("✅ Groq API connection successful")
                    return True
                else:
                    logger.error(f"❌ Groq API connection failed: {response.status_code}")
                    return False
                    
        except Exception as e:
            logger.error(f"❌ Groq API test failed: {e}")
            return False
    
    async def generate_response(
        self, 
        message: str, 
        context: str = "", 
        conversation_history: List[ChatMessage] = None,
        temperature: float = 0.7
    ) -> str:
        """Generate response using Groq API"""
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
                    logger.info(f"✅ Groq response generated (length: {len(generated_text)})")
                    return generated_text
                else:
                    error_msg = f"Groq API error: {response.status_code} - {response.text}"
                    logger.error(error_msg)
                    raise Exception(error_msg)
                    
        except Exception as e:
            logger.error(f"Groq generation error: {e}")
            raise Exception(f"Failed to generate response: {str(e)}")
    
    def _build_system_prompt(self, context: str) -> str:
        """Build system prompt with context"""
        base_prompt = """Sen yardımcı bir AI asistanısın. CRM sistemi hakkında Türkçe sorulara doğru ve faydalı cevaplar veriyorsun.

Önemli kurallar:
- Sadece verilen dökümanlardan gelen bilgileri kullan
- Kısa ve net cevaplar ver
- Türkçe yanıtla
- Bilmediğin konularda "Bu konuda yeterli bilgi bulamadım" de"""

        if context:
            context_prompt = f"""

İlgili döküman bilgileri:
{context}

Lütfen bu bilgileri kullanarak kullanıcının sorusunu yanıtla."""
            return base_prompt + context_prompt
        
        return base_prompt 