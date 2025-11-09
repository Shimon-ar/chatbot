/**
 * InputBox component for user message input.
 *
 * This component provides a styled input field with icon buttons for
 * sending messages to the chatbot. It handles Enter key submission
 * and prevents sending empty messages.
 */

import { useState, KeyboardEvent } from 'react';

/**
 * Props for the InputBox component.
 */
interface InputBoxProps {
  /**
   * Callback function invoked when user sends a message.
   * Receives the trimmed message text as a parameter.
   */
  onSendMessage: (message: string) => void;

  /**
   * Whether the input should be disabled.
   * Typically set to true while waiting for a response.
   */
  disabled: boolean;
}

/**
 * InputBox component with message input and send functionality.
 *
 * Features:
 * - Text input with placeholder
 * - Enter key to send (Shift+Enter for new line support prepared)
 * - Automatic whitespace trimming
 * - Prevents empty message submission
 * - Clears input after sending
 * - Decorative icon buttons (plus, microphone, waveform)
 *
 * @param props - Component props
 * @returns Rendered input box component
 *
 * @example
 * ```tsx
 * <InputBox
 *   onSendMessage={(msg) => console.log('Sending:', msg)}
 *   disabled={false}
 * />
 * ```
 */
export default function InputBox({ onSendMessage, disabled }: InputBoxProps) {
  // Local state for the input field value
  const [input, setInput] = useState('');

  /**
   * Handles the send action when user submits a message.
   *
   * Validates that:
   * - Input is not empty after trimming
   * - Component is not disabled
   *
   * Then calls onSendMessage with the trimmed text and clears the input.
   */
  const handleSend = () => {
    if (input.trim() && !disabled) {
      onSendMessage(input.trim());
      setInput('');
    }
  };

  /**
   * Handles keyboard events for the input field.
   *
   * Triggers send on Enter key (without Shift modifier).
   * This allows for potential Shift+Enter for multi-line input in future.
   *
   * @param e - Keyboard event from the input field
   */
  const handleKeyPress = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="p-6 pb-8 bg-[#2d2d2d]">
      <div className="max-w-4xl mx-auto">
        <div className="flex gap-3 items-center bg-[#3a3a3a] rounded-full px-4 py-3 border border-gray-700">
          {/* Plus Icon */}
          <button className="flex-shrink-0 text-gray-400 hover:text-white transition-colors">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <line x1="12" y1="5" x2="12" y2="19"></line>
              <line x1="5" y1="12" x2="19" y2="12"></line>
            </svg>
          </button>

          {/* Input */}
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                handleSend();
              }
            }}
            placeholder="Ask anything"
            disabled={disabled}
            className="flex-1 bg-transparent text-white placeholder-gray-500 focus:outline-none disabled:cursor-not-allowed"
          />

          {/* Microphone Icon */}
          <button className="flex-shrink-0 text-gray-400 hover:text-white transition-colors">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"></path>
              <path d="M19 10v2a7 7 0 0 1-14 0v-2"></path>
              <line x1="12" y1="19" x2="12" y2="23"></line>
              <line x1="8" y1="23" x2="16" y2="23"></line>
            </svg>
          </button>

          {/* Waveform Icon */}
          <button className="flex-shrink-0 text-gray-400 hover:text-white transition-colors">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <line x1="3" y1="12" x2="3" y2="16"></line>
              <line x1="7" y1="8" x2="7" y2="16"></line>
              <line x1="11" y1="6" x2="11" y2="18"></line>
              <line x1="15" y1="10" x2="15" y2="14"></line>
              <line x1="19" y1="4" x2="19" y2="20"></line>
              <line x1="21" y1="8" x2="21" y2="16"></line>
            </svg>
          </button>
        </div>
      </div>
    </div>
  );
}
