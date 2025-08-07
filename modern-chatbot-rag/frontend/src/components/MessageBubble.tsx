import React, { useState } from 'react'
import { User, Bot, Clock, ExternalLink, ChevronDown, ChevronUp } from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { ChatMessage } from '../types/chat'

interface MessageBubbleProps {
  message: ChatMessage
}

const MessageBubble: React.FC<MessageBubbleProps> = ({ message }) => {
  const [showSources, setShowSources] = useState(false)
  const isUser = message.role === 'user'
  
  const formatTime = (date: Date) => {
    return date.toLocaleTimeString('en-US', { 
      hour: '2-digit', 
      minute: '2-digit' 
    })
  }

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-4`}>
      <div className={`flex max-w-4xl ${isUser ? 'flex-row-reverse' : 'flex-row'} items-start space-x-3`}>
        {/* Avatar */}
        <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
          isUser 
            ? 'bg-primary-500 text-white' 
            : message.isError 
              ? 'bg-red-500 text-white' 
              : 'bg-gray-200 text-gray-600'
        }`}>
          {isUser ? <User className="w-4 h-4" /> : <Bot className="w-4 h-4" />}
        </div>

        {/* Message Content */}
        <div className={`flex-1 ${isUser ? 'mr-3' : 'ml-3'}`}>
          <div className={`chat-message ${isUser ? 'user' : 'assistant'} ${
            message.isError ? 'bg-red-50 border-red-200' : ''
          }`}>
            {/* Message Text */}
            <div className="message-content">
              {isUser ? (
                <p className="whitespace-pre-wrap">{message.content}</p>
              ) : (
                <ReactMarkdown 
                  remarkPlugins={[remarkGfm]}
                  className="prose prose-sm max-w-none"
                  components={{
                    // Custom styling for markdown elements
                    code: ({ node, inline, ...props }) => (
                      inline ? 
                        <code className="bg-gray-100 px-1 py-0.5 rounded text-sm" {...props} /> :
                        <code className="block bg-gray-100 p-2 rounded text-sm overflow-x-auto" {...props} />
                    ),
                    a: ({ node, ...props }) => (
                      <a className="text-primary-600 hover:text-primary-800 underline" {...props} />
                    )
                  }}
                >
                  {message.content}
                </ReactMarkdown>
              )}
            </div>

            {/* Timestamp */}
            <div className={`flex items-center mt-2 text-xs ${
              isUser ? 'text-blue-100' : 'text-gray-400'
            }`}>
              <Clock className="w-3 h-3 mr-1" />
              {formatTime(message.timestamp)}
            </div>

            {/* Sources */}
            {!isUser && message.sources && message.sources.length > 0 && (
              <div className="mt-3 border-t pt-2">
                <button
                  onClick={() => setShowSources(!showSources)}
                  className="flex items-center text-xs text-gray-500 hover:text-gray-700 transition-colors"
                >
                  <ExternalLink className="w-3 h-3 mr-1" />
                  {message.sources.length} source{message.sources.length > 1 ? 's' : ''}
                  {showSources ? <ChevronUp className="w-3 h-3 ml-1" /> : <ChevronDown className="w-3 h-3 ml-1" />}
                </button>

                {showSources && (
                  <div className="mt-2 space-y-2">
                    {message.sources.map((source, index) => (
                      <div key={source.id} className="bg-gray-50 p-2 rounded text-xs">
                        <div className="flex justify-between items-start mb-1">
                          <span className="font-medium text-gray-700">
                            {source.metadata.title || `Source ${index + 1}`}
                          </span>
                          <span className="text-gray-400">
                            {(source.score * 100).toFixed(1)}% match
                          </span>
                        </div>
                        <p className="text-gray-600 line-clamp-2">
                          {source.metadata.text?.substring(0, 150)}...
                        </p>
                        {source.metadata.source && (
                          <div className="mt-1">
                            <span className="text-gray-400">From: {source.metadata.source}</span>
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default MessageBubble 