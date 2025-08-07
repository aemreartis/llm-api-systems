from fastapi import FastAPI, Request, HTTPException
from pydantic import BaseModel
import faiss, pickle
import numpy as np
import os
from fastapi.staticfiles import StaticFiles
from groq import Groq

# Environment variables
os.environ["TOKENIZERS_PARALLELISM"] = "false"  # Tokenizers uyarısını önle
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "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")

# Groq client'ı başlat
groq_client = Groq(api_key=GROQ_API_KEY)

print("🏆 High-Performance Local Embedding Mode")
print("Loading top MTEB-ranked model...")

# Load high-performance local model
try:
    from sentence_transformers import SentenceTransformer
    
    # Try best performing models in order of MTEB ranking
    models_to_try = [
        ("sentence-transformers/all-mpnet-base-v2", "Top MTEB performer (local)"),
        ("BAAI/bge-large-en-v1.5", "MTEB leaderboard top 5"),
        ("sentence-transformers/all-MiniLM-L6-v2", "Reliable fallback")
    ]
    
    model = None
    for model_name, description in models_to_try:
        try:
            print(f"🔄 Trying {model_name} - {description}")
            model = SentenceTransformer(model_name)
            print(f"✅ Successfully loaded: {model_name}")
            print(f"📊 Model info: {description}")
            break
        except Exception as e:
            print(f"❌ Failed to load {model_name}: {e}")
            continue
    
    if model is None:
        raise Exception("No models could be loaded")
        
except ImportError:
    print("❌ Installing sentence-transformers...")
    import subprocess
    subprocess.check_call(["pip", "install", "sentence-transformers"])
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer("sentence-transformers/all-mpnet-base-v2")
    print("✅ Installed and loaded: all-mpnet-base-v2")

def embed(text):
    """Text için embedding oluştur - High-performance local model"""
    try:
        embedding = model.encode([text])
        print(f"✅ Local embedding success (size: {embedding.shape[1]})")
        return embedding[0]
    except Exception as e:
        print(f"Embedding hatası: {e}")
        raise HTTPException(status_code=500, detail=f"Embedding failed: {str(e)}")

# FAISS ve dökümanları yükle
try:
    index = faiss.read_index("app/vectorstore/faiss.index")
    with open("app/vectorstore/docs.pkl", "rb") as f:
        docs = pickle.load(f)
    print(f"FAISS index yüklendi. Toplam döküman: {len(docs)}")
except Exception as e:
    print(f"FAISS yükleme hatası: {e}")
    raise Exception("Vectorstore yüklenemedi. Önce embed_and_index.py çalıştırın.")

# API başlat
app = FastAPI(title="CRM Chatbot API", description="CRM yardım chatbot servisi")

class Query(BaseModel):
    question: str

@app.post("/chat")
def chat(q: Query):
    """Kullanıcı sorusuna CRM dökümanlarına göre cevap ver"""
    try:
        # Soruyu embedding'e çevir (High-performance local model)
        vec = embed(q.question)
        
        # En yakın dökümanları bul
        D, I = index.search(np.array([vec]).astype('float32'), k=3)
        
        # Context oluştur
        context = "\n".join([docs[i].page_content for i in I[0] if i < len(docs)])
        
        if not context.strip():
            return {"response": "Üzgünüm, bu konuda yardımcı olacak bilgi bulamadım."}

        prompt = f"""CRM yardım dokümanına göre kullanıcıya Türkçe cevap ver:

Belgeler:
{context}

Kullanıcı Sorusu: {q.question}

Lütfen sadece belgelerdeki bilgilere dayanarak cevap ver.
"""

        completion = groq_client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": "Sen CRM sistemi yardım botusun. Sadece verilen belgelerdeki bilgilere dayanarak Türkçe cevap ver."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=500,
            temperature=0.7
        )

        return {"response": completion.choices[0].message.content}
    
    except Exception as e:
        print(f"Chat hatası: {e}")
        raise HTTPException(status_code=500, detail="Cevap oluşturulamadı")

@app.get("/health")
def health_check():
    """Sağlık kontrolü endpoint'i"""
    model_name = model.model_name if hasattr(model, 'model_name') else "Unknown"
    return {
        "status": "healthy",
        "mode": "High-Performance Local",
        "model": model_name,
        "performance": "MTEB Top-Ranked",
        "embedding_size": model.get_sentence_embedding_dimension() if hasattr(model, 'get_sentence_embedding_dimension') else "Unknown",
        "index_size": index.ntotal if 'index' in globals() else 0,
        "docs_count": len(docs) if 'docs' in globals() else 0
    }

@app.get("/test-embedding")
def test_embedding():
    """Test embedding functionality"""
    try:
        result = embed("test text")
        return {
            "status": "success",
            "embedding_size": len(result),
            "sample": result[:5].tolist(),
            "model": model.model_name if hasattr(model, 'model_name') else "Unknown"
        }
    except Exception as e:
        return {
            "status": "error", 
            "error": str(e)
        }

@app.get("/model-info")
def model_info():
    """Get model information"""
    return {
        "model_name": model.model_name if hasattr(model, 'model_name') else "Unknown",
        "embedding_dimension": model.get_sentence_embedding_dimension() if hasattr(model, 'get_sentence_embedding_dimension') else "Unknown",
        "max_seq_length": model.max_seq_length if hasattr(model, 'max_seq_length') else "Unknown",
        "performance_rank": "MTEB Top-Tier",
        "type": "Local High-Performance Model"
    }

# Static dosyaları en son mount et (API endpoint'leri öncelikli olsun)
app.mount("/", StaticFiles(directory="public", html=True), name="static")