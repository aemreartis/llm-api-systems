# Modern RAG Chatbot

A production-ready Retrieval-Augmented Generation (RAG) chatbot built with modern technologies and free-tier cloud services.

## 🏗️ Architecture

- **LLM**: DeepSeek API (free trial + promotional pricing)
- **Embeddings**: Cohere (free developer tier)
- **Vector DB**: Pinecone (free tier - 100k vectors)
- **Backend**: FastAPI (Python)
- **Frontend**: React + TypeScript + Tailwind CSS
- **Hosting**: Vercel (frontend) + Railway (backend)

## ✨ Features

- 🤖 **Modern RAG Pipeline**: Retrieval-augmented generation for accurate responses
- 📚 **Source Attribution**: Shows which documents were used to generate responses
- 💬 **Conversation Memory**: Maintains context across the chat session
- 🎨 **Beautiful UI**: Modern, responsive React interface with Tailwind CSS
- 📱 **Mobile Friendly**: Fully responsive design
- 🔄 **Real-time Health Monitoring**: Live API status indicators
- 🚀 **Production Ready**: Proper error handling, logging, and monitoring

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Node.js 18+
- API Keys for:
  - [DeepSeek](https://platform.deepseek.com/)
  - [Cohere](https://dashboard.cohere.ai/)
  - [Pinecone](https://www.pinecone.io/)

### 1. Clone and Setup

```bash
git clone <your-repo-url>
cd modern-chatbot-rag

# Setup backend
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Setup frontend
cd ../frontend
npm install
```

### 2. Environment Configuration

Copy the example environment file and configure your API keys:

```bash
# Backend
cd backend
cp config.env.example .env

# Edit .env with your API keys:
# DEEPSEEK_API_KEY=your_deepseek_api_key_here
# COHERE_API_KEY=your_cohere_api_key_here
# PINECONE_API_KEY=your_pinecone_api_key_here
# PINECONE_ENVIRONMENT=us-east-1-aws
# PINECONE_INDEX_NAME=chatbot-rag-index
# ... (see config.env.example for all options)
```

### 3. Initialize Pinecone Index

The system will automatically create a Pinecone index on first run, but you can also create it manually:

```bash
cd backend
python -c "
from app.services.pinecone_service import PineconeService
import asyncio
service = PineconeService()
asyncio.run(service.create_index_if_not_exists())
"
```

### 4. Run Development Servers

```bash
# Terminal 1 - Backend
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2 - Frontend
cd frontend
npm run dev
```

Visit http://localhost:3000 to see the application!

## 📦 Project Structure

```
modern-chatbot-rag/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── main.py         # FastAPI application
│   │   ├── models/         # Pydantic models
│   │   └── services/       # External API services
│   │       ├── deepseek_service.py
│   │       ├── cohere_service.py
│   │       └── pinecone_service.py
│   ├── requirements.txt    # Python dependencies
│   ├── config.env.example  # Environment variables template
│   └── railway.json        # Railway deployment config
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── services/       # API service
│   │   ├── types/          # TypeScript types
│   │   └── App.tsx        # Main application
│   ├── package.json        # Node.js dependencies
│   └── vercel.json        # Vercel deployment config
└── docs/                  # Documentation
```

## 🚀 Deployment

### Backend Deployment (Railway)

1. **Create Railway Account**: Sign up at [railway.app](https://railway.app)

2. **Deploy Backend**:
   ```bash
   # Install Railway CLI
   npm install -g @railway/cli
   
   # Login and deploy
   railway login
   cd backend
   railway deploy
   ```

3. **Configure Environment Variables**:
   - Go to your Railway dashboard
   - Add all environment variables from `config.env.example`
   - Set your API keys

4. **Custom Domain (Optional)**:
   - Add a custom domain in Railway settings
   - Update the frontend configuration

### Frontend Deployment (Vercel)

1. **Create Vercel Account**: Sign up at [vercel.com](https://vercel.com)

2. **Deploy Frontend**:
   ```bash
   # Install Vercel CLI
   npm install -g vercel
   
   # Deploy
   cd frontend
   vercel
   ```

3. **Configure Environment Variables**:
   - Add `VITE_API_URL` pointing to your Railway backend
   - Update `vercel.json` with your backend domain

4. **Update CORS Settings**:
   - Update backend `ALLOWED_ORIGINS` to include your Vercel domain

## 🔧 API Endpoints

### Core Endpoints

- `GET /` - API information
- `GET /health` - Health check with service status
- `POST /chat` - Main chat endpoint
- `POST /upload-documents` - Upload documents for indexing
- `GET /stats` - System statistics
- `DELETE /documents/{namespace}` - Delete documents

### Example Chat Request

```json
{
  "message": "What can you help me with?",
  "conversation_history": [],
  "namespace": "default",
  "context_limit": 5,
  "temperature": 0.7
}
```

### Example Response

```json
{
  "response": "I can help you with...",
  "sources": [
    {
      "id": "doc_123",
      "score": 0.89,
      "metadata": {
        "text": "Relevant content...",
        "title": "Document Title",
        "source": "knowledge_base"
      }
    }
  ],
  "context_used": true,
  "processing_time": 1.23
}
```

## 📚 Adding Documents

### Via API

```python
import requests

documents = [
    {
        "id": "doc_1",
        "title": "Getting Started Guide",
        "content": "This is a comprehensive guide...",
        "source": "documentation",
        "namespace": "default"
    }
]

response = requests.post(
    "http://localhost:8000/upload-documents",
    json=documents
)
```

### Bulk Upload Script

```python
# scripts/upload_docs.py
import asyncio
from app.services.cohere_service import CohereService
from app.services.pinecone_service import PineconeService

async def upload_documents_from_folder(folder_path):
    cohere = CohereService()
    pinecone = PineconeService()
    
    # Process documents...
    # Generate embeddings...
    # Upload to Pinecone...
```

## 🔧 Configuration

### API Rate Limits

Free tier limits:
- **DeepSeek**: Varies by promotion
- **Cohere**: 100 requests/month (free tier)
- **Pinecone**: 100k vectors, 5 indexes

### Performance Optimization

1. **Embedding Caching**: Cache embeddings for repeated queries
2. **Connection Pooling**: Reuse HTTP connections
3. **Batch Processing**: Process multiple documents at once
4. **Vector Indexing**: Optimize Pinecone index configuration

## 🚨 Troubleshooting

### Common Issues

1. **"API Key not found"**
   - Ensure all API keys are set in environment variables
   - Check for typos in variable names

2. **"Pinecone index not found"**
   - Run the index creation script
   - Verify Pinecone environment and project settings

3. **"CORS errors"**
   - Add your frontend domain to `ALLOWED_ORIGINS`
   - Check Vercel domain configuration

4. **"Slow responses"**
   - Check API rate limits
   - Consider upgrading to paid tiers
   - Optimize vector search parameters

### Debugging

```bash
# Enable debug logging
export LOG_LEVEL=DEBUG

# Check API connectivity
curl http://localhost:8000/health

# Test individual services
python -c "
import asyncio
from app.services.deepseek_service import DeepSeekService
service = DeepSeekService()
print(asyncio.run(service.test_connection()))
"
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- [DeepSeek](https://www.deepseek.com/) for the LLM API
- [Cohere](https://cohere.ai/) for embedding services
- [Pinecone](https://www.pinecone.io/) for vector database
- [FastAPI](https://fastapi.tiangolo.com/) for the backend framework
- [React](https://reactjs.org/) and [Tailwind CSS](https://tailwindcss.com/) for the frontend

## 🔮 Roadmap

- [ ] Document upload via UI
- [ ] Conversation persistence
- [ ] Multiple knowledge base support
- [ ] Advanced analytics dashboard
- [ ] Multi-language support
- [ ] Voice input/output
- [ ] Integration with popular documentation platforms
- [ ] Advanced RAG techniques (hybrid search, re-ranking) 