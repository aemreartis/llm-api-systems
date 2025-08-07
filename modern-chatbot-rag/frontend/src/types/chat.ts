export interface ChatMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
  sources?: SourceDocument[]
  isError?: boolean
}

export interface SourceDocument {
  id: string
  score: number
  metadata: {
    text: string
    title?: string
    source?: string
    [key: string]: any
  }
}

export interface ChatRequest {
  message: string
  conversation_history?: ChatMessage[]
  namespace?: string
  context_limit?: number
  temperature?: number
}

export interface ChatResponse {
  response: string
  sources: SourceDocument[]
  context_used: boolean
  processing_time?: number
}

export interface ApiStatus {
  status: 'healthy' | 'degraded' | 'unhealthy'
  services: {
    deepseek: string
    cohere: string
    pinecone: string
  }
}

export interface DocumentUpload {
  id: string
  title: string
  content: string
  source?: string
  namespace?: string
  metadata?: Record<string, any>
}

export interface ApiError {
  error: string
  error_code?: string
  details?: Record<string, any>
  timestamp: string
} 