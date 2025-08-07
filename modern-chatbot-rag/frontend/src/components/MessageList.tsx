import React from 'react'
import MessageBubble from './MessageBubble'
import TypingIndicator from './TypingIndicator'
import { ChatMessage } from '../types/chat'

interface MessageListProps {
  messages: ChatMessage[]
  isLoading: boolean
}

const MessageList: React.FC<MessageListProps> = ({ messages, isLoading }) => {
  return (
    <div className="p-4 space-y-4">
      {messages.map((message) => (
        <MessageBubble key={message.id} message={message} />
      ))}
      
      {isLoading && <TypingIndicator />}
    </div>
  )
}

export default MessageList 