import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import ChatInterface from '../ChatInterface';

// Mock fetch
global.fetch = jest.fn();

// Helper to create a mock SSE response
function createMockSSEResponse(events: string[]): Response {
  const encoder = new TextEncoder();
  const stream = new ReadableStream({
    start(controller) {
      for (const event of events) {
        controller.enqueue(encoder.encode(`data: ${event}\n\n`));
      }
      controller.close();
    },
  });

  return {
    ok: true,
    body: stream,
  } as Response;
}

describe('ChatInterface Component', () => {
  beforeEach(() => {
    (fetch as jest.Mock).mockClear();
  });

  it('renders initial welcome message', () => {
    render(<ChatInterface />);

    expect(screen.getByText("What's on your mind today?")).toBeInTheDocument();
  });

  it('renders InputBox component', () => {
    render(<ChatInterface />);

    const input = screen.getByPlaceholderText('Ask anything');
    expect(input).toBeInTheDocument();
  });

  it('sends a message and displays it', async () => {
    const user = userEvent.setup();
    const mockEvents = [
      JSON.stringify({ type: 'session', session_id: 'test-session-123' }),
      JSON.stringify({ type: 'chunk', content: 'Hello' }),
      JSON.stringify({ type: 'chunk', content: ' there' }),
      JSON.stringify({ type: 'done' }),
    ];

    (fetch as jest.Mock).mockResolvedValue(createMockSSEResponse(mockEvents));

    render(<ChatInterface />);

    const input = screen.getByPlaceholderText('Ask anything');
    await user.type(input, 'Test message{Enter}');

    // User message should appear immediately
    expect(screen.getByText('Test message')).toBeInTheDocument();

    // Wait for assistant response
    await waitFor(() => {
      expect(screen.getByText('Hello there')).toBeInTheDocument();
    });
  });

  it('re-enables input after message sending completes', async () => {
    const user = userEvent.setup();
    const mockEvents = [
      JSON.stringify({ type: 'session', session_id: 'test-session-123' }),
      JSON.stringify({ type: 'chunk', content: 'Response' }),
      JSON.stringify({ type: 'done' }),
    ];

    (fetch as jest.Mock).mockResolvedValue(createMockSSEResponse(mockEvents));

    render(<ChatInterface />);

    const input = screen.getByPlaceholderText('Ask anything');

    // Input should be enabled initially
    expect(input).not.toBeDisabled();

    await user.type(input, 'Test{Enter}');

    // Wait for response to complete and input to be re-enabled
    await waitFor(() => {
      expect(screen.getByText('Response')).toBeInTheDocument();
    });

    expect(input).not.toBeDisabled();
  });

  it('maintains session ID across multiple messages', async () => {
    const user = userEvent.setup();
    const sessionId = 'persistent-session-123';

    // First message
    const mockEvents1 = [
      JSON.stringify({ type: 'session', session_id: sessionId }),
      JSON.stringify({ type: 'chunk', content: 'First response' }),
      JSON.stringify({ type: 'done' }),
    ];

    (fetch as jest.Mock).mockResolvedValueOnce(createMockSSEResponse(mockEvents1));

    render(<ChatInterface />);

    const input = screen.getByPlaceholderText('Ask anything');
    await user.type(input, 'First message{Enter}');

    await waitFor(() => {
      expect(screen.getByText('First response')).toBeInTheDocument();
    });

    // Second message should use the same session ID
    const mockEvents2 = [
      JSON.stringify({ type: 'session', session_id: sessionId }),
      JSON.stringify({ type: 'chunk', content: 'Second response' }),
      JSON.stringify({ type: 'done' }),
    ];

    (fetch as jest.Mock).mockResolvedValueOnce(createMockSSEResponse(mockEvents2));

    await user.type(input, 'Second message{Enter}');

    await waitFor(() => {
      expect(screen.getByText('Second response')).toBeInTheDocument();
    });

    // Verify fetch was called with session_id on second request
    expect(fetch).toHaveBeenCalledTimes(2);
    const secondCallBody = JSON.parse((fetch as jest.Mock).mock.calls[1][1].body);
    expect(secondCallBody.session_id).toBe(sessionId);
  });

  it('handles streaming response chunks correctly', async () => {
    const user = userEvent.setup();
    const mockEvents = [
      JSON.stringify({ type: 'session', session_id: 'test-session' }),
      JSON.stringify({ type: 'chunk', content: 'Word' }),
      JSON.stringify({ type: 'chunk', content: ' by' }),
      JSON.stringify({ type: 'chunk', content: ' word' }),
      JSON.stringify({ type: 'done' }),
    ];

    (fetch as jest.Mock).mockResolvedValue(createMockSSEResponse(mockEvents));

    render(<ChatInterface />);

    const input = screen.getByPlaceholderText('Ask anything');
    await user.type(input, 'Test{Enter}');

    // Final message should combine all chunks
    await waitFor(() => {
      expect(screen.getByText('Word by word')).toBeInTheDocument();
    });
  });

  it('handles error response from server', async () => {
    const user = userEvent.setup();
    const mockEvents = [
      JSON.stringify({ type: 'session', session_id: 'test-session' }),
      JSON.stringify({ type: 'error', message: 'Server error occurred' }),
    ];

    (fetch as jest.Mock).mockResolvedValue(createMockSSEResponse(mockEvents));

    // Mock console.error to avoid cluttering test output
    const consoleSpy = jest.spyOn(console, 'error').mockImplementation();

    render(<ChatInterface />);

    const input = screen.getByPlaceholderText('Ask anything');
    await user.type(input, 'Test{Enter}');

    await waitFor(() => {
      expect(input).not.toBeDisabled();
    });

    consoleSpy.mockRestore();
  });

  it('handles fetch error gracefully', async () => {
    const user = userEvent.setup();
    (fetch as jest.Mock).mockRejectedValue(new Error('Network error'));

    const consoleSpy = jest.spyOn(console, 'error').mockImplementation();

    render(<ChatInterface />);

    const input = screen.getByPlaceholderText('Ask anything');
    await user.type(input, 'Test{Enter}');

    await waitFor(() => {
      expect(screen.getByText('Sorry, I encountered an error. Please try again.')).toBeInTheDocument();
    });

    consoleSpy.mockRestore();
  });

  it('displays conversation history correctly', async () => {
    const user = userEvent.setup();

    // First message exchange
    const mockEvents1 = [
      JSON.stringify({ type: 'session', session_id: 'test-session' }),
      JSON.stringify({ type: 'chunk', content: 'First response' }),
      JSON.stringify({ type: 'done' }),
    ];

    (fetch as jest.Mock).mockResolvedValueOnce(createMockSSEResponse(mockEvents1));

    render(<ChatInterface />);

    const input = screen.getByPlaceholderText('Ask anything');
    await user.type(input, 'First question{Enter}');

    await waitFor(() => {
      expect(screen.getByText('First response')).toBeInTheDocument();
    });

    // Second message exchange
    const mockEvents2 = [
      JSON.stringify({ type: 'session', session_id: 'test-session' }),
      JSON.stringify({ type: 'chunk', content: 'Second response' }),
      JSON.stringify({ type: 'done' }),
    ];

    (fetch as jest.Mock).mockResolvedValueOnce(createMockSSEResponse(mockEvents2));

    await user.type(input, 'Second question{Enter}');

    await waitFor(() => {
      expect(screen.getByText('Second response')).toBeInTheDocument();
    });

    // Both message pairs should be visible
    expect(screen.getByText('First question')).toBeInTheDocument();
    expect(screen.getByText('First response')).toBeInTheDocument();
    expect(screen.getByText('Second question')).toBeInTheDocument();
    expect(screen.getByText('Second response')).toBeInTheDocument();
  });

  it('calls fetch with correct parameters', async () => {
    const user = userEvent.setup();
    const mockEvents = [
      JSON.stringify({ type: 'session', session_id: 'test-session' }),
      JSON.stringify({ type: 'done' }),
    ];

    (fetch as jest.Mock).mockResolvedValue(createMockSSEResponse(mockEvents));

    render(<ChatInterface />);

    const input = screen.getByPlaceholderText('Ask anything');
    await user.type(input, 'Test message{Enter}');

    await waitFor(() => {
      expect(fetch).toHaveBeenCalledWith(
        'http://localhost:8000/query',
        expect.objectContaining({
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            query: 'Test message',
            session_id: null,
          }),
        })
      );
    });
  });

  it('handles invalid JSON in SSE stream', async () => {
    const user = userEvent.setup();
    const encoder = new TextEncoder();
    const stream = new ReadableStream({
      start(controller) {
        controller.enqueue(encoder.encode('data: invalid json\n\n'));
        controller.enqueue(encoder.encode(`data: ${JSON.stringify({ type: 'done' })}\n\n`));
        controller.close();
      },
    });

    (fetch as jest.Mock).mockResolvedValue({
      ok: true,
      body: stream,
    } as Response);

    const consoleSpy = jest.spyOn(console, 'error').mockImplementation();

    render(<ChatInterface />);

    const input = screen.getByPlaceholderText('Ask anything');
    await user.type(input, 'Test{Enter}');

    await waitFor(() => {
      expect(input).not.toBeDisabled();
    });

    consoleSpy.mockRestore();
  });

  it('hides welcome message after first message', async () => {
    const user = userEvent.setup();
    const mockEvents = [
      JSON.stringify({ type: 'session', session_id: 'test-session' }),
      JSON.stringify({ type: 'chunk', content: 'Response' }),
      JSON.stringify({ type: 'done' }),
    ];

    (fetch as jest.Mock).mockResolvedValue(createMockSSEResponse(mockEvents));

    render(<ChatInterface />);

    // Welcome message should be visible initially
    expect(screen.getByText("What's on your mind today?")).toBeInTheDocument();

    const input = screen.getByPlaceholderText('Ask anything');
    await user.type(input, 'Hello{Enter}');

    // Welcome message should disappear
    await waitFor(() => {
      expect(screen.queryByText("What's on your mind today?")).not.toBeInTheDocument();
    });
  });
});
