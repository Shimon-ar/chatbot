"""Pytest configuration and shared fixtures"""
import pytest
from fastapi.testclient import TestClient
from src.main import app
from src.services.ollama_service import OllamaService
from src.models import Message


@pytest.fixture
def test_client():
    """FastAPI test client fixture"""
    return TestClient(app)


@pytest.fixture
def ollama_service():
    """Clean OllamaService instance for testing"""
    service = OllamaService()
    yield service
    # Clean up sessions after each test
    service.sessions.clear()


@pytest.fixture
def mock_session_id():
    """Standard test session ID"""
    return "test-session-123"


@pytest.fixture
def sample_messages():
    """Sample messages for testing"""
    return [
        Message(role="user", content="Hello"),
        Message(role="assistant", content="Hi there!"),
        Message(role="user", content="How are you?"),
    ]


@pytest.fixture
def mock_ollama_response():
    """Mock Ollama API response chunks"""
    return [
        '{"response": "Hello", "done": false}',
        '{"response": " there", "done": false}',
        '{"response": "!", "done": true}',
    ]
