import { render, screen } from '@testing-library/react';
import MessageList from '../MessageList';
import { Message } from '@/types/chat';

describe('MessageList Component', () => {
  it('renders empty state when no messages and not loading', () => {
    render(<MessageList messages={[]} isLoading={false} />);

    expect(screen.getByText('Start a conversation...')).toBeInTheDocument();
  });

  it('does not show empty state when loading', () => {
    render(<MessageList messages={[]} isLoading={true} />);

    expect(screen.queryByText('Start a conversation...')).not.toBeInTheDocument();
  });

  it('renders user messages correctly', () => {
    const messages: Message[] = [
      { role: 'user', content: 'Hello!' },
    ];

    render(<MessageList messages={messages} isLoading={false} />);

    expect(screen.getByText('Hello!')).toBeInTheDocument();
  });

  it('renders assistant messages correctly', () => {
    const messages: Message[] = [
      { role: 'assistant', content: 'Hi there!' },
    ];

    render(<MessageList messages={messages} isLoading={false} />);

    expect(screen.getByText('Hi there!')).toBeInTheDocument();
  });

  it('renders multiple messages in correct order', () => {
    const messages: Message[] = [
      { role: 'user', content: 'First message' },
      { role: 'assistant', content: 'Second message' },
      { role: 'user', content: 'Third message' },
    ];

    render(<MessageList messages={messages} isLoading={false} />);

    const messageElements = screen.getAllByText(/message/);
    expect(messageElements).toHaveLength(3);
    expect(messageElements[0]).toHaveTextContent('First message');
    expect(messageElements[1]).toHaveTextContent('Second message');
    expect(messageElements[2]).toHaveTextContent('Third message');
  });

  it('applies correct styling for user messages', () => {
    const messages: Message[] = [
      { role: 'user', content: 'User message' },
    ];

    const { container } = render(<MessageList messages={messages} isLoading={false} />);

    const messageContainer = container.querySelector('.justify-end');
    expect(messageContainer).toBeInTheDocument();

    const messageBox = container.querySelector('.bg-blue-600');
    expect(messageBox).toBeInTheDocument();
  });

  it('applies correct styling for assistant messages', () => {
    const messages: Message[] = [
      { role: 'assistant', content: 'Assistant message' },
    ];

    const { container } = render(<MessageList messages={messages} isLoading={false} />);

    const messageContainer = container.querySelector('.justify-start');
    expect(messageContainer).toBeInTheDocument();

    const messageBox = container.querySelector('.bg-gray-100');
    expect(messageBox).toBeInTheDocument();
  });

  it('shows loading indicator when isLoading is true', () => {
    const { container } = render(<MessageList messages={[]} isLoading={true} />);

    const loadingIndicator = container.querySelector('.animate-bounce');
    expect(loadingIndicator).toBeInTheDocument();
  });

  it('shows loading indicator after messages', () => {
    const messages: Message[] = [
      { role: 'user', content: 'Hello' },
    ];

    const { container } = render(<MessageList messages={messages} isLoading={true} />);

    expect(screen.getByText('Hello')).toBeInTheDocument();
    const loadingIndicator = container.querySelector('.animate-bounce');
    expect(loadingIndicator).toBeInTheDocument();
  });

  it('does not show loading indicator when not loading', () => {
    const messages: Message[] = [
      { role: 'user', content: 'Hello' },
    ];

    const { container } = render(<MessageList messages={messages} isLoading={false} />);

    const loadingIndicator = container.querySelector('.animate-bounce');
    expect(loadingIndicator).not.toBeInTheDocument();
  });

  it('renders messages with line breaks correctly', () => {
    const messages: Message[] = [
      { role: 'user', content: 'First line\nSecond line\nThird line' },
    ];

    const { container } = render(<MessageList messages={messages} isLoading={false} />);

    // Check that the paragraph element contains the text with line breaks
    const paragraph = container.querySelector('p');
    expect(paragraph?.textContent).toBe('First line\nSecond line\nThird line');
  });

  it('handles empty message content', () => {
    const messages: Message[] = [
      { role: 'user', content: '' },
    ];

    const { container } = render(<MessageList messages={messages} isLoading={false} />);

    expect(container.querySelector('.bg-blue-600')).toBeInTheDocument();
  });

  it('renders long messages without overflow issues', () => {
    const longMessage = 'A'.repeat(1000);
    const messages: Message[] = [
      { role: 'user', content: longMessage },
    ];

    const { container } = render(<MessageList messages={messages} isLoading={false} />);

    const messageBox = container.querySelector('.max-w-\\[70\\%\\]');
    expect(messageBox).toBeInTheDocument();
    expect(screen.getByText(longMessage)).toBeInTheDocument();
  });

  it('handles alternating message roles', () => {
    const messages: Message[] = [
      { role: 'user', content: 'Hello' },
      { role: 'assistant', content: 'Hi' },
      { role: 'user', content: 'How are you?' },
      { role: 'assistant', content: "I'm good!" },
    ];

    const { container } = render(<MessageList messages={messages} isLoading={false} />);

    const userMessages = container.querySelectorAll('.bg-blue-600');
    const assistantMessages = container.querySelectorAll('.bg-gray-100');

    expect(userMessages).toHaveLength(2);
    expect(assistantMessages).toHaveLength(2);
  });

  it('preserves whitespace in messages', () => {
    const messages: Message[] = [
      { role: 'user', content: '  spaced  message  ' },
    ];

    const { container } = render(<MessageList messages={messages} isLoading={false} />);

    // Check that the paragraph element contains the text with preserved whitespace
    const paragraph = container.querySelector('p');
    expect(paragraph?.textContent).toBe('  spaced  message  ');
  });
});
