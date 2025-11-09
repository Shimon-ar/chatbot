/**
 * Type definitions for chat-related data structures.
 *
 * This module defines TypeScript interfaces used throughout the frontend
 * for type-safe handling of chat messages and server responses.
 */

/**
 * Represents a single message in a conversation.
 *
 * Messages are the fundamental unit of conversation, containing both
 * the sender's role and the message content. These are displayed in
 * the chat interface and maintained in conversation history.
 *
 * @property role - The sender of the message
 *   - 'user': Messages sent by the human user
 *   - 'assistant': Responses from the AI chatbot
 * @property content - The text content of the message
 *
 * @example
 * ```typescript
 * const userMessage: Message = {
 *   role: 'user',
 *   content: 'Hello, how are you?'
 * };
 *
 * const assistantMessage: Message = {
 *   role: 'assistant',
 *   content: 'I am doing well, thank you!'
 * };
 * ```
 */
export interface Message {
  role: 'user' | 'assistant';
  content: string;
}

/**
 * Represents a Server-Sent Event (SSE) response from the chat API.
 *
 * The backend streams responses using SSE, sending different event types
 * to coordinate the streaming process. Each event contains a type field
 * and optional additional data based on the event type.
 *
 * @property type - The type of SSE event received:
 *   - 'session': Initial event containing the session ID for continuity
 *   - 'chunk': Incremental response content (streamed piece by piece)
 *   - 'done': Signals that the response is complete
 *   - 'error': Indicates an error occurred during processing
 *
 * @property session_id - Present in 'session' events; unique identifier
 *   for maintaining conversation context across requests
 *
 * @property content - Present in 'chunk' events; a fragment of the
 *   assistant's response that should be appended to build the full message
 *
 * @property message - Present in 'error' events; describes what went wrong
 *
 * @example
 * Session event:
 * ```typescript
 * const sessionEvent: ChatResponse = {
 *   type: 'session',
 *   session_id: 'abc-123-def-456'
 * };
 * ```
 *
 * @example
 * Chunk event:
 * ```typescript
 * const chunkEvent: ChatResponse = {
 *   type: 'chunk',
 *   content: 'Hello '
 * };
 * ```
 *
 * @example
 * Done event:
 * ```typescript
 * const doneEvent: ChatResponse = {
 *   type: 'done'
 * };
 * ```
 *
 * @example
 * Error event:
 * ```typescript
 * const errorEvent: ChatResponse = {
 *   type: 'error',
 *   message: 'Connection to Ollama failed'
 * };
 * ```
 */
export interface ChatResponse {
  type: 'session' | 'chunk' | 'done' | 'error';
  session_id?: string;
  content?: string;
  message?: string;
}
