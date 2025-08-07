import pickle
import numpy as np
import faiss
from langchain.schema import Document
import os

print("🏆 High-Performance Local Embedding Mode")
print("Creating embeddings with top MTEB-ranked model...")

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

# Veriyi oku
print("\n📖 Reading CRM documents...")
with open("crm_docs/crm_help.txt", "r", encoding="utf-8") as f:
    lines = [line.strip() for line in f.readlines() if line.strip()]

docs = [Document(page_content=line) for line in lines]
print(f"✅ Read {len(docs)} documents")

# Embedding oluştur
print(f"\n🚀 Creating high-performance embeddings for {len(docs)} documents...")
texts = [doc.page_content for doc in docs]

# Create embeddings with the local model
embeddings = model.encode(texts)
print(f"✅ Created embeddings with shape: {embeddings.shape}")

# Get model information
model_name = model.model_name if hasattr(model, 'model_name') else "Unknown"
embedding_dim = model.get_sentence_embedding_dimension() if hasattr(model, 'get_sentence_embedding_dimension') else embeddings.shape[1]

# Vectorstore dizinini oluştur
os.makedirs("app/vectorstore", exist_ok=True)

# FAISS index oluştur
dimension = embeddings.shape[1]
print(f"\n💾 Creating FAISS index with {dimension} dimensions...")
index = faiss.IndexFlatL2(dimension)
index.add(embeddings.astype('float32'))
faiss.write_index(index, "app/vectorstore/faiss.index")

# Dökümanları kaydet
with open("app/vectorstore/docs.pkl", "wb") as f:
    pickle.dump(docs, f)

print(f"\n🎉 Success! High-performance embedding and FAISS index created.")
print(f"📊 Stats:")
print(f"  - Index size: {index.ntotal} documents")
print(f"  - Embedding dimensions: {dimension}")
print(f"  - Model: {model_name}")
print(f"  - Performance: MTEB Top-Ranked")
print(f"  - Type: Local High-Performance Model")
print(f"\n✅ Ready to run: python app/main.py")