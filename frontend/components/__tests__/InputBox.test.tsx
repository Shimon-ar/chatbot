import { render, screen, fireEvent } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import InputBox from '../InputBox';

describe('InputBox Component', () => {
  const mockOnSendMessage = jest.fn();

  beforeEach(() => {
    mockOnSendMessage.mockClear();
  });

  it('renders input field with placeholder', () => {
    render(<InputBox onSendMessage={mockOnSendMessage} disabled={false} />);

    const input = screen.getByPlaceholderText('Ask anything');
    expect(input).toBeInTheDocument();
  });

  it('allows typing in the input field', async () => {
    const user = userEvent.setup();
    render(<InputBox onSendMessage={mockOnSendMessage} disabled={false} />);

    const input = screen.getByPlaceholderText('Ask anything');
    await user.type(input, 'Hello, world!');

    expect(input).toHaveValue('Hello, world!');
  });

  it('calls onSendMessage when Enter key is pressed', async () => {
    const user = userEvent.setup();
    render(<InputBox onSendMessage={mockOnSendMessage} disabled={false} />);

    const input = screen.getByPlaceholderText('Ask anything');
    await user.type(input, 'Test message{Enter}');

    expect(mockOnSendMessage).toHaveBeenCalledWith('Test message');
    expect(input).toHaveValue(''); // Input should be cleared
  });

  it('does not call onSendMessage when Shift+Enter is pressed', async () => {
    const user = userEvent.setup();
    render(<InputBox onSendMessage={mockOnSendMessage} disabled={false} />);

    const input = screen.getByPlaceholderText('Ask anything');
    await user.type(input, 'Test message');

    // Simulate Shift+Enter
    fireEvent.keyDown(input, { key: 'Enter', shiftKey: true });

    expect(mockOnSendMessage).not.toHaveBeenCalled();
    expect(input).toHaveValue('Test message');
  });

  it('does not send empty or whitespace-only messages', async () => {
    const user = userEvent.setup();
    render(<InputBox onSendMessage={mockOnSendMessage} disabled={false} />);

    const input = screen.getByPlaceholderText('Ask anything');

    // Try to send empty message
    await user.type(input, '{Enter}');
    expect(mockOnSendMessage).not.toHaveBeenCalled();

    // Try to send whitespace-only message
    await user.type(input, '   {Enter}');
    expect(mockOnSendMessage).not.toHaveBeenCalled();
  });

  it('trims whitespace from messages', async () => {
    const user = userEvent.setup();
    render(<InputBox onSendMessage={mockOnSendMessage} disabled={false} />);

    const input = screen.getByPlaceholderText('Ask anything');
    await user.type(input, '  Hello world  {Enter}');

    expect(mockOnSendMessage).toHaveBeenCalledWith('Hello world');
  });

  it('disables input when disabled prop is true', () => {
    render(<InputBox onSendMessage={mockOnSendMessage} disabled={true} />);

    const input = screen.getByPlaceholderText('Ask anything');
    expect(input).toBeDisabled();
  });

  it('does not send message when disabled', async () => {
    const user = userEvent.setup();
    render(<InputBox onSendMessage={mockOnSendMessage} disabled={true} />);

    const input = screen.getByPlaceholderText('Ask anything');

    // Input is disabled, but we can still try
    await user.type(input, 'Test{Enter}');

    expect(mockOnSendMessage).not.toHaveBeenCalled();
  });

  it('clears input after sending message', async () => {
    const user = userEvent.setup();
    render(<InputBox onSendMessage={mockOnSendMessage} disabled={false} />);

    const input = screen.getByPlaceholderText('Ask anything');
    await user.type(input, 'Test message{Enter}');

    expect(input).toHaveValue('');
  });

  it('renders all icon buttons', () => {
    const { container } = render(
      <InputBox onSendMessage={mockOnSendMessage} disabled={false} />
    );

    const buttons = container.querySelectorAll('button');
    expect(buttons).toHaveLength(3); // Plus, microphone, waveform icons
  });

  it('handles multiple rapid messages', async () => {
    const user = userEvent.setup();
    render(<InputBox onSendMessage={mockOnSendMessage} disabled={false} />);

    const input = screen.getByPlaceholderText('Ask anything');

    await user.type(input, 'First message{Enter}');
    await user.type(input, 'Second message{Enter}');
    await user.type(input, 'Third message{Enter}');

    expect(mockOnSendMessage).toHaveBeenCalledTimes(3);
    expect(mockOnSendMessage).toHaveBeenNthCalledWith(1, 'First message');
    expect(mockOnSendMessage).toHaveBeenNthCalledWith(2, 'Second message');
    expect(mockOnSendMessage).toHaveBeenNthCalledWith(3, 'Third message');
  });
});
