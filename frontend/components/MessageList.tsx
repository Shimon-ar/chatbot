/**
 * MessageList component for displaying chat conversation.
 *
 * This component renders all messages in the conversation with appropriate
 * styling based on the sender (user or assistant). It also displays a
 * loading indicator when the assistant is generating a response.
 */

import { Message } from '@/types/chat';

/**
 * Props for the MessageList component.
 */
interface MessageListProps {
  /**
   * Array of messages to display in chronological order.
   * Each message contains a role (user/assistant) and content.
   */
  messages: Message[];

  /**
   * Whether the assistant is currently generating a response.
   * When true, displays an animated loading indicator.
   */
  isLoading: boolean;
}

/**
 * MessageList component that displays the conversation history.
 *
 * Features:
 * - Displays user messages aligned to the right in blue
 * - Displays assistant messages aligned to the left in gray
 * - Shows an empty state when no messages exist
 * - Displays animated loading indicator during response generation
 * - Preserves whitespace and line breaks in messages
 * - Responsive width (max 70% of container)
 *
 * @param props - Component props
 * @returns Rendered message list component
 *
 * @example
 * ```tsx
 * const messages = [
 *   { role: 'user', content: 'Hello!' },
 *   { role: 'assistant', content: 'Hi there! How can I help?' }
 * ];
 *
 * <MessageList messages={messages} isLoading={false} />
 * ```
 *
 * @example
 * Loading state:
 * ```tsx
 * <MessageList messages={messages} isLoading={true} />
 * ```
 */
export default function MessageList({ messages, isLoading }: MessageListProps) {
  return (
    <div className="flex-1 overflow-y-auto p-6 space-y-4">
      {messages.length === 0 && !isLoading && (
        <div className="flex items-center justify-center h-full text-gray-500">
          <p className="text-lg">Start a conversation...</p>
        </div>
      )}

      {messages.map((message, index) => (
        <div
          key={index}
          className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
        >
          <div
            className={`max-w-[70%] rounded-2xl px-6 py-3 ${
              message.role === 'user'
                ? 'bg-blue-600 text-white'
                : 'bg-gray-100 text-gray-900'
            }`}
          >
            <p className="whitespace-pre-wrap break-words">{message.content}</p>
          </div>
        </div>
      ))}

      {isLoading && (
        <div className="flex justify-start">
          <div className="max-w-[70%] rounded-2xl px-6 py-3 bg-gray-100">
            <div className="flex space-x-2">
              <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
              <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
              <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
