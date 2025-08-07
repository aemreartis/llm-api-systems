import React, { useState } from 'react'
import { X, Trash2, RefreshCw, Settings, Database, Upload, BarChart3 } from 'lucide-react'
import { ApiStatus } from '../types/chat'

interface SidebarProps {
  isOpen: boolean
  onClose: () => void
  onClearMessages: () => void
  apiStatus: ApiStatus | null
  onRefreshStatus: () => void
}

const Sidebar: React.FC<SidebarProps> = ({
  isOpen,
  onClose,
  onClearMessages,
  apiStatus,
  onRefreshStatus
}) => {
  const [activeTab, setActiveTab] = useState<'settings' | 'status' | 'upload'>('settings')

  if (!isOpen) return null

  const handleClearWithConfirm = () => {
    if (window.confirm('Are you sure you want to clear all messages?')) {
      onClearMessages()
      onClose()
    }
  }

  return (
    <>
      {/* Overlay */}
      <div 
        className="fixed inset-0 bg-black bg-opacity-50 z-40 lg:hidden"
        onClick={onClose}
      />

      {/* Sidebar */}
      <div className="fixed left-0 top-0 h-full w-80 bg-white shadow-lg z-50 lg:relative lg:z-auto">
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b border-gray-200">
          <h2 className="text-lg font-semibold text-gray-900">Control Panel</h2>
          <button
            onClick={onClose}
            className="p-1 hover:bg-gray-100 rounded transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Tabs */}
        <div className="flex border-b border-gray-200">
          <button
            onClick={() => setActiveTab('settings')}
            className={`flex-1 py-3 px-4 text-sm font-medium ${
              activeTab === 'settings' 
                ? 'border-b-2 border-primary-500 text-primary-600 bg-primary-50' 
                : 'text-gray-500 hover:text-gray-700'
            }`}
          >
            <Settings className="w-4 h-4 mx-auto mb-1" />
            Settings
          </button>
          <button
            onClick={() => setActiveTab('status')}
            className={`flex-1 py-3 px-4 text-sm font-medium ${
              activeTab === 'status' 
                ? 'border-b-2 border-primary-500 text-primary-600 bg-primary-50' 
                : 'text-gray-500 hover:text-gray-700'
            }`}
          >
            <BarChart3 className="w-4 h-4 mx-auto mb-1" />
            Status
          </button>
          <button
            onClick={() => setActiveTab('upload')}
            className={`flex-1 py-3 px-4 text-sm font-medium ${
              activeTab === 'upload' 
                ? 'border-b-2 border-primary-500 text-primary-600 bg-primary-50' 
                : 'text-gray-500 hover:text-gray-700'
            }`}
          >
            <Upload className="w-4 h-4 mx-auto mb-1" />
            Upload
          </button>
        </div>

        {/* Content */}
        <div className="p-4 overflow-y-auto" style={{ height: 'calc(100vh - 140px)' }}>
          {activeTab === 'settings' && (
            <div className="space-y-4">
              <div>
                <h3 className="text-sm font-medium text-gray-900 mb-3">Chat Settings</h3>
                
                <button
                  onClick={handleClearWithConfirm}
                  className="w-full flex items-center space-x-2 p-3 bg-red-50 text-red-700 rounded-lg hover:bg-red-100 transition-colors"
                >
                  <Trash2 className="w-4 h-4" />
                  <span>Clear All Messages</span>
                </button>
              </div>

              <div className="pt-4 border-t border-gray-200">
                <h3 className="text-sm font-medium text-gray-900 mb-3">Model Configuration</h3>
                <div className="space-y-3 text-sm text-gray-600">
                  <div className="flex justify-between">
                    <span>LLM Provider:</span>
                    <span className="font-medium">DeepSeek API</span>
                  </div>
                  <div className="flex justify-between">
                    <span>Embeddings:</span>
                    <span className="font-medium">Cohere v3.0</span>
                  </div>
                  <div className="flex justify-between">
                    <span>Vector DB:</span>
                    <span className="font-medium">Pinecone</span>
                  </div>
                </div>
              </div>

              <div className="pt-4 border-t border-gray-200">
                <h3 className="text-sm font-medium text-gray-900 mb-3">Features</h3>
                <div className="space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-gray-600">RAG Context</span>
                    <div className="w-2 h-2 bg-green-400 rounded-full" />
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-gray-600">Source Attribution</span>
                    <div className="w-2 h-2 bg-green-400 rounded-full" />
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-gray-600">Conversation Memory</span>
                    <div className="w-2 h-2 bg-green-400 rounded-full" />
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'status' && (
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-medium text-gray-900">System Status</h3>
                <button
                  onClick={onRefreshStatus}
                  className="p-1 hover:bg-gray-100 rounded transition-colors"
                  title="Refresh status"
                >
                  <RefreshCw className="w-4 h-4" />
                </button>
              </div>

              {apiStatus ? (
                <div className="space-y-3">
                  <div className="p-3 bg-gray-50 rounded-lg">
                    <div className="text-sm font-medium text-gray-900 mb-2">Overall Status</div>
                    <div className={`text-sm font-semibold ${
                      apiStatus.status === 'healthy' ? 'text-green-600' :
                      apiStatus.status === 'degraded' ? 'text-yellow-600' :
                      'text-red-600'
                    }`}>
                      {apiStatus.status.toUpperCase()}
                    </div>
                  </div>

                  <div className="space-y-2">
                    <div className="text-sm font-medium text-gray-900">Service Health</div>
                    
                    {Object.entries(apiStatus.services).map(([service, status]) => (
                      <div key={service} className="flex items-center justify-between p-2 bg-gray-50 rounded">
                        <span className="text-sm text-gray-600 capitalize">{service}</span>
                        <div className="flex items-center space-x-2">
                          <div className={`w-2 h-2 rounded-full ${
                            status === 'healthy' ? 'bg-green-400' : 'bg-red-400'
                          }`} />
                          <span className="text-sm font-medium">{status}</span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              ) : (
                <div className="text-center py-8 text-gray-500">
                  <Database className="w-8 h-8 mx-auto mb-2 opacity-50" />
                  <p className="text-sm">Loading status...</p>
                </div>
              )}
            </div>
          )}

          {activeTab === 'upload' && (
            <div className="space-y-4">
              <h3 className="text-sm font-medium text-gray-900">Document Upload</h3>
              
              <div className="text-center py-8 text-gray-500 border-2 border-dashed border-gray-300 rounded-lg">
                <Upload className="w-8 h-8 mx-auto mb-2 opacity-50" />
                <p className="text-sm">Document upload feature</p>
                <p className="text-xs mt-1">Coming soon...</p>
              </div>

              <div className="text-xs text-gray-500">
                <p>Supported formats: PDF, TXT, MD, DOCX</p>
                <p>Max file size: 10MB</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </>
  )
}

export default Sidebar 