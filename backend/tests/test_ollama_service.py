"""Unit tests for OllamaService"""
import pytest
from unittest.mock import AsyncMock, Mock, patch
import httpx
from src.services.ollama_service import OllamaService
from src.models import Message


class TestOllamaServiceInit:
    """Tests for OllamaService initialization"""

    def test_default_initialization(self):
        """Test service initializes with default values"""
        service = OllamaService()
        assert service.base_url == "http://127.0.0.1:11434"
        assert service.model == "gemma3:4b"
        assert service.sessions == {}

    def test_custom_initialization(self):
        """Test service initializes with custom values"""
        service = OllamaService(
            base_url="http://custom:8080",
            model="custom-model"
        )
        assert service.base_url == "http://custom:8080"
        assert service.model == "custom-model"
        assert service.sessions == {}


class TestConversationHistory:
    """Tests for conversation history management"""

    def test_get_empty_conversation_history(self, ollama_service, mock_session_id):
        """Test getting conversation history for new session"""
        history = ollama_service.get_conversation_history(mock_session_id)
        assert history == []
        assert mock_session_id in ollama_service.sessions

    def test_add_message_to_new_session(self, ollama_service, mock_session_id):
        """Test adding message to new session"""
        message = Message(role="user", content="Hello")
        ollama_service.add_message(mock_session_id, message)

        history = ollama_service.get_conversation_history(mock_session_id)
        assert len(history) == 1
        assert history[0].role == "user"
        assert history[0].content == "Hello"

    def test_add_multiple_messages(self, ollama_service, mock_session_id, sample_messages):
        """Test adding multiple messages to session"""
        for msg in sample_messages:
            ollama_service.add_message(mock_session_id, msg)

        history = ollama_service.get_conversation_history(mock_session_id)
        assert len(history) == 3
        assert history[0].content == "Hello"
        assert history[1].content == "Hi there!"
        assert history[2].content == "How are you?"

    def test_separate_sessions(self, ollama_service):
        """Test that different sessions maintain separate histories"""
        session1 = "session-1"
        session2 = "session-2"

        ollama_service.add_message(session1, Message(role="user", content="Message 1"))
        ollama_service.add_message(session2, Message(role="user", content="Message 2"))

        history1 = ollama_service.get_conversation_history(session1)
        history2 = ollama_service.get_conversation_history(session2)

        assert len(history1) == 1
        assert len(history2) == 1
        assert history1[0].content == "Message 1"
        assert history2[0].content == "Message 2"


class TestBuildPrompt:
    """Tests for prompt building with conversation history"""

    def test_build_prompt_no_history(self, ollama_service, mock_session_id):
        """Test building prompt with no conversation history"""
        prompt = ollama_service.build_prompt(mock_session_id, "Hello")
        assert prompt == "Hello"

    def test_build_prompt_with_history(self, ollama_service, mock_session_id, sample_messages):
        """Test building prompt with conversation history"""
        for msg in sample_messages:
            ollama_service.add_message(mock_session_id, msg)

        prompt = ollama_service.build_prompt(mock_session_id, "Tell me more")

        expected = (
            "User: Hello\n"
            "Assistant: Hi there!\n"
            "User: How are you?\n"
            "User: Tell me more\n"
            "Assistant:"
        )
        assert prompt == expected

    def test_build_prompt_format(self, ollama_service, mock_session_id):
        """Test that prompt is correctly formatted"""
        ollama_service.add_message(
            mock_session_id,
            Message(role="user", content="First question")
        )
        ollama_service.add_message(
            mock_session_id,
            Message(role="assistant", content="First answer")
        )

        prompt = ollama_service.build_prompt(mock_session_id, "Second question")

        assert "User: First question" in prompt
        assert "Assistant: First answer" in prompt
        assert "User: Second question" in prompt
        assert prompt.endswith("Assistant:")


class TestGenerateStreamingResponse:
    """Tests for streaming response generation"""

    @pytest.mark.asyncio
    async def test_generate_streaming_response_success(
        self,
        ollama_service,
        mock_session_id,
        mock_ollama_response
    ):
        """Test successful streaming response"""
        # Create async iterator for aiter_lines
        async def mock_aiter_lines():
            for line in mock_ollama_response:
                yield line

        mock_response = Mock()
        mock_response.raise_for_status = Mock()
        mock_response.aiter_lines = mock_aiter_lines

        # Create mock stream context manager
        class MockStream:
            async def __aenter__(self):
                return mock_response
            async def __aexit__(self, *args):
                return None

        # Create mock client context manager
        class MockClient:
            def stream(self, method, url, **kwargs):
                return MockStream()
            async def __aenter__(self):
                return self
            async def __aexit__(self, *args):
                return None

        with patch("httpx.AsyncClient", return_value=MockClient()):
            chunks = []
            async for chunk in ollama_service.generate_streaming_response(
                mock_session_id,
                "Hello"
            ):
                chunks.append(chunk)

            assert chunks == ["Hello", " there", "!"]

            # Verify user message was added
            history = ollama_service.get_conversation_history(mock_session_id)
            assert len(history) == 2
            assert history[0].role == "user"
            assert history[0].content == "Hello"

            # Verify assistant response was added
            assert history[1].role == "assistant"
            assert history[1].content == "Hello there!"

    @pytest.mark.asyncio
    async def test_generate_streaming_response_with_context(
        self,
        ollama_service,
        mock_session_id
    ):
        """Test that streaming uses conversation context"""
        # Add some history
        ollama_service.add_message(
            mock_session_id,
            Message(role="user", content="Previous message")
        )
        ollama_service.add_message(
            mock_session_id,
            Message(role="assistant", content="Previous response")
        )

        async def mock_aiter_lines():
            yield '{"response": "OK", "done": true}'

        mock_response = Mock()
        mock_response.raise_for_status = Mock()
        mock_response.aiter_lines = mock_aiter_lines

        class MockStream:
            async def __aenter__(self):
                return mock_response
            async def __aexit__(self, *args):
                return None

        class MockClient:
            def stream(self, method, url, **kwargs):
                return MockStream()
            async def __aenter__(self):
                return self
            async def __aexit__(self, *args):
                return None

        with patch("httpx.AsyncClient", return_value=MockClient()):
            chunks = []
            async for chunk in ollama_service.generate_streaming_response(
                mock_session_id,
                "New message"
            ):
                chunks.append(chunk)

            # Verify history now contains all messages
            history = ollama_service.get_conversation_history(mock_session_id)
            assert len(history) == 4
            assert history[2].content == "New message"
            assert history[3].content == "OK"

    @pytest.mark.asyncio
    async def test_generate_streaming_response_http_error(
        self,
        ollama_service,
        mock_session_id
    ):
        """Test handling of HTTP errors"""
        mock_response = Mock()
        mock_response.raise_for_status = Mock(
            side_effect=httpx.HTTPStatusError(
                "Error",
                request=Mock(),
                response=Mock()
            )
        )

        class MockStream:
            async def __aenter__(self):
                return mock_response
            async def __aexit__(self, *args):
                return None

        class MockClient:
            def stream(self, method, url, **kwargs):
                return MockStream()
            async def __aenter__(self):
                return self
            async def __aexit__(self, *args):
                return None

        with patch("httpx.AsyncClient", return_value=MockClient()):
            with pytest.raises(httpx.HTTPStatusError):
                async for _ in ollama_service.generate_streaming_response(
                    mock_session_id,
                    "Hello"
                ):
                    pass

    @pytest.mark.asyncio
    async def test_generate_streaming_response_invalid_json(
        self,
        ollama_service,
        mock_session_id
    ):
        """Test handling of invalid JSON in response"""
        async def mock_aiter_lines():
            yield "invalid json"
            yield '{"response": "valid", "done": true}'

        mock_response = Mock()
        mock_response.raise_for_status = Mock()
        mock_response.aiter_lines = mock_aiter_lines

        class MockStream:
            async def __aenter__(self):
                return mock_response
            async def __aexit__(self, *args):
                return None

        class MockClient:
            def stream(self, method, url, **kwargs):
                return MockStream()
            async def __aenter__(self):
                return self
            async def __aexit__(self, *args):
                return None

        with patch("httpx.AsyncClient", return_value=MockClient()):
            chunks = []
            async for chunk in ollama_service.generate_streaming_response(
                mock_session_id,
                "Hello"
            ):
                chunks.append(chunk)

            # Should skip invalid JSON and process valid response
            assert chunks == ["valid"]
