import React from 'react'
import { Menu, MessageSquare, Activity, AlertCircle, CheckCircle } from 'lucide-react'
import { ApiStatus } from '../types/chat'

interface HeaderProps {
  onToggleSidebar: () => void
  apiStatus: ApiStatus | null
  messageCount: number
}

const Header: React.FC<HeaderProps> = ({ onToggleSidebar, apiStatus, messageCount }) => {
  const getStatusColor = (status?: string) => {
    switch (status) {
      case 'healthy': return 'text-green-500'
      case 'degraded': return 'text-yellow-500'
      case 'unhealthy': return 'text-red-500'
      default: return 'text-gray-400'
    }
  }

  const getStatusIcon = (status?: string) => {
    switch (status) {
      case 'healthy': return <CheckCircle className="w-4 h-4" />
      case 'degraded': return <AlertCircle className="w-4 h-4" />
      case 'unhealthy': return <AlertCircle className="w-4 h-4" />
      default: return <Activity className="w-4 h-4" />
    }
  }

  return (
    <header className="bg-white border-b border-gray-200 px-4 py-3">
      <div className="flex items-center justify-between">
        {/* Left Section */}
        <div className="flex items-center space-x-4">
          <button
            onClick={onToggleSidebar}
            className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
            aria-label="Toggle sidebar"
          >
            <Menu className="w-5 h-5" />
          </button>
          
          <div className="flex items-center space-x-2">
            <h1 className="text-xl font-semibold text-gray-900">Modern RAG Chatbot</h1>
            <span className="text-xs bg-primary-100 text-primary-700 px-2 py-1 rounded-full">
              Beta
            </span>
          </div>
        </div>

        {/* Right Section */}
        <div className="flex items-center space-x-6">
          {/* Message Count */}
          <div className="flex items-center space-x-2 text-gray-600">
            <MessageSquare className="w-4 h-4" />
            <span className="text-sm">{messageCount} messages</span>
          </div>

          {/* API Status */}
          <div className="flex items-center space-x-2">
            <div className={`flex items-center space-x-1 ${getStatusColor(apiStatus?.status)}`}>
              {getStatusIcon(apiStatus?.status)}
              <span className="text-sm font-medium">
                {apiStatus?.status || 'unknown'}
              </span>
            </div>
            
            {/* Service Status Details */}
            {apiStatus && (
              <div className="hidden md:flex items-center space-x-3 text-xs">
                <div className="flex items-center space-x-1">
                  <div className={`w-2 h-2 rounded-full ${
                    apiStatus.services.deepseek === 'healthy' ? 'bg-green-400' : 'bg-red-400'
                  }`} />
                  <span>DeepSeek</span>
                </div>
                <div className="flex items-center space-x-1">
                  <div className={`w-2 h-2 rounded-full ${
                    apiStatus.services.cohere === 'healthy' ? 'bg-green-400' : 'bg-red-400'
                  }`} />
                  <span>Cohere</span>
                </div>
                <div className="flex items-center space-x-1">
                  <div className={`w-2 h-2 rounded-full ${
                    apiStatus.services.pinecone === 'healthy' ? 'bg-green-400' : 'bg-red-400'
                  }`} />
                  <span>Pinecone</span>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </header>
  )
}

export default Header 