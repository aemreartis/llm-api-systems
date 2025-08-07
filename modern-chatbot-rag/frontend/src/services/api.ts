import axios, { AxiosInstance, AxiosResponse } from 'axios'
import { ChatRequest, ChatResponse, ApiStatus, DocumentUpload } from '../types/chat'

class ApiService {
  private client: AxiosInstance

  constructor() {
    this.client = axios.create({
      baseURL: import.meta.env.VITE_API_URL || '/api',
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    })

    // Request interceptor
    this.client.interceptors.request.use(
      (config) => {
        console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`)
        return config
      },
      (error) => {
        console.error('API Request Error:', error)
        return Promise.reject(error)
      }
    )

    // Response interceptor
    this.client.interceptors.response.use(
      (response: AxiosResponse) => {
        console.log(`API Response: ${response.status} ${response.config.url}`)
        return response
      },
      (error) => {
        console.error('API Response Error:', error.response?.data || error.message)
        return Promise.reject(error)
      }
    )
  }

  async sendMessage(request: ChatRequest): Promise<ChatResponse> {
    try {
      const response = await this.client.post<ChatResponse>('/chat', request)
      return response.data
    } catch (error) {
      console.error('Send message error:', error)
      throw this.handleError(error)
    }
  }

  async getHealth(): Promise<ApiStatus> {
    try {
      const response = await this.client.get<ApiStatus>('/health')
      return response.data
    } catch (error) {
      console.error('Health check error:', error)
      throw this.handleError(error)
    }
  }

  async uploadDocuments(documents: DocumentUpload[]): Promise<{ message: string; indexed_count: number }> {
    try {
      const response = await this.client.post('/upload-documents', documents)
      return response.data
    } catch (error) {
      console.error('Upload documents error:', error)
      throw this.handleError(error)
    }
  }

  async getStats(): Promise<any> {
    try {
      const response = await this.client.get('/stats')
      return response.data
    } catch (error) {
      console.error('Get stats error:', error)
      throw this.handleError(error)
    }
  }

  async deleteNamespace(namespace: string): Promise<{ message: string }> {
    try {
      const response = await this.client.delete(`/documents/${namespace}`)
      return response.data
    } catch (error) {
      console.error('Delete namespace error:', error)
      throw this.handleError(error)
    }
  }

  async getApiInfo(): Promise<any> {
    try {
      const response = await this.client.get('/')
      return response.data
    } catch (error) {
      console.error('Get API info error:', error)
      throw this.handleError(error)
    }
  }

  private handleError(error: any): Error {
    if (error.response) {
      // Server responded with error status
      const { status, data } = error.response
      return new Error(`API Error ${status}: ${data.detail || data.error || 'Unknown error'}`)
    } else if (error.request) {
      // Request was made but no response received
      return new Error('Network error: Unable to reach the server')
    } else {
      // Something else happened
      return new Error(`Request error: ${error.message}`)
    }
  }
}

export const apiService = new ApiService() 