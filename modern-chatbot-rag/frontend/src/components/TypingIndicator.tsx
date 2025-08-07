import React from 'react'
import { Bot } from 'lucide-react'

const TypingIndicator: React.FC = () => {
  return (
    <div className="flex justify-start mb-4">
      <div className="flex items-start space-x-3">
        {/* Avatar */}
        <div className="flex-shrink-0 w-8 h-8 rounded-full bg-gray-200 text-gray-600 flex items-center justify-center">
          <Bot className="w-4 h-4" />
        </div>

        {/* Typing Animation */}
        <div className="bg-white border border-gray-200 rounded-lg p-4 max-w-xs">
          <div className="flex items-center space-x-1">
            <span className="text-sm text-gray-500">AI is thinking</span>
            <div className="typing-indicator ml-2">
              <div className="typing-dot"></div>
              <div className="typing-dot"></div>
              <div className="typing-dot"></div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default TypingIndicator 