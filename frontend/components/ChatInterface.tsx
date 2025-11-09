/**
 * Main chat interface component.
 *
 * This component orchestrates the entire chat experience, managing:
 * - Conversation state and message history
 * - API communication with streaming responses
 * - Session management for conversation continuity
 * - Real-time message updates during streaming
 * - Auto-scrolling to latest messages
 */

'use client';

import { useState, useRef, useEffect } from 'react';
import MessageList from './MessageList';
import InputBox from './InputBox';
import { Message, ChatResponse } from '@/types/chat';

// API URL from environment variable, with fallback to local development
const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

/**
 * ChatInterface - The main chat application component.
 *
 * This component manages the complete chat experience:
 * 1. Displays conversation history via MessageList
 * 2. Provides input via InputBox
 * 3. Handles Server-Sent Events (SSE) for streaming responses
 * 4. Maintains session state across multiple queries
 * 5. Auto-scrolls to show latest messages
 *
 * **State Management:**
 * - `messages`: Full conversation history (user + assistant messages)
 * - `isLoading`: Whether assistant is currently responding
 * - `sessionId`: Unique ID for conversation continuity
 *
 * **SSE Flow:**
 * 1. User sends message → added to messages immediately
 * 2. `session` event → stores session ID for future requests
 * 3. `chunk` events → incrementally builds assistant response
 * 4. `done` event → marks loading complete
 * 5. Error handling → displays error message if request fails
 *
 * @returns Rendered chat interface
 *
 * @example
 * ```tsx
 * // Used in page.tsx
 * export default function Home() {
 *   return <ChatInterface />;
 * }
 * ```
 */
export default function ChatInterface() {
  // Conversation history state
  const [messages, setMessages] = useState<Message[]>([]);

  // Loading state while waiting for assistant response
  const [isLoading, setIsLoading] = useState(false);

  // Session ID for maintaining conversation context
  const [sessionId, setSessionId] = useState<string | null>(null);

  // Ref for auto-scrolling to bottom of messages
  const messagesEndRef = useRef<HTMLDivElement>(null);

  /**
   * Scrolls the message list to the bottom.
   * Called automatically when new messages are added.
   */
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  // Auto-scroll when messages change
  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  /**
   * Handles sending a user message and receiving the streaming response.
   *
   * This function:
   * 1. Adds the user message to the conversation
   * 2. Makes a POST request to /query endpoint
   * 3. Processes Server-Sent Events (SSE) stream
   * 4. Updates messages in real-time as chunks arrive
   * 5. Handles errors gracefully
   *
   * **SSE Processing:**
   * - Reads response stream chunk by chunk
   * - Parses each SSE event (format: "data: {json}\n\n")
   * - Updates UI incrementally for smooth streaming effect
   * - Maintains session ID for conversation continuity
   *
   * @param content - The user's message text
   *
   * @example
   * ```tsx
   * handleSendMessage("What is TypeScript?");
   * // 1. Adds user message immediately
   * // 2. Streams assistant response word by word
   * // 3. Updates UI in real-time
   * ```
   */
  const handleSendMessage = async (content: string) => {
    // Add user message to conversation immediately for instant feedback
    const userMessage: Message = { role: 'user', content };
    setMessages((prev) => [...prev, userMessage]);
    setIsLoading(true);

    try {
      // Make POST request to backend API
      const response = await fetch(`${API_URL}/query`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: content,
          session_id: sessionId, // Include session ID for context
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to fetch response');
      }

      // Get stream reader from response body
      const reader = response.body?.getReader();
      const decoder = new TextDecoder();

      if (!reader) {
        throw new Error('No response body');
      }

      let assistantMessage = '';
      let currentSessionId = sessionId;

      // Read stream until complete
      while (true) {
        const { done, value } = await reader.read();

        if (done) break;

        // Decode binary chunk to text
        const chunk = decoder.decode(value);
        const lines = chunk.split('\n');

        // Process each line (SSE events are line-based)
        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              // Parse JSON data from SSE event
              const data: ChatResponse = JSON.parse(line.slice(6));

              if (data.type === 'session' && data.session_id) {
                // Store session ID for future requests
                currentSessionId = data.session_id;
                setSessionId(currentSessionId);
              } else if (data.type === 'chunk' && data.content) {
                // Append chunk to full response
                assistantMessage += data.content;

                // Update UI in real-time with growing message
                setMessages((prev) => {
                  const newMessages = [...prev];
                  const lastMessage = newMessages[newMessages.length - 1];

                  if (lastMessage && lastMessage.role === 'assistant') {
                    // Update existing assistant message
                    newMessages[newMessages.length - 1] = {
                      role: 'assistant',
                      content: assistantMessage,
                    };
                  } else {
                    // Add new assistant message
                    newMessages.push({
                      role: 'assistant',
                      content: assistantMessage,
                    });
                  }

                  return newMessages;
                });
              } else if (data.type === 'done') {
                // Response complete, stop loading indicator
                setIsLoading(false);
              } else if (data.type === 'error') {
                // Server reported an error
                console.error('Error from server:', data.message);
                setIsLoading(false);
              }
            } catch (e) {
              // Skip malformed JSON events
              console.error('Failed to parse SSE data:', e);
            }
          }
        }
      }
    } catch (error) {
      // Handle network or parsing errors
      console.error('Error sending message:', error);
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: 'Sorry, I encountered an error. Please try again.',
        },
      ]);
      setIsLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-screen bg-[#2d2d2d]">
      {/* Messages */}
      <div className="flex-1 overflow-hidden flex items-center justify-center">
        {messages.length === 0 ? (
          <div className="text-center">
            <h1 className="text-4xl font-normal text-white mb-8">
              What's on your mind today?
            </h1>
          </div>
        ) : (
          <div className="w-full h-full">
            <MessageList messages={messages} isLoading={isLoading} />
            <div ref={messagesEndRef} />
          </div>
        )}
      </div>

      {/* Input */}
      <InputBox onSendMessage={handleSendMessage} disabled={isLoading} />
    </div>
  );
}
