"""Unit tests for Pydantic models"""
import pytest
from pydantic import ValidationError
from src.models import Message, QueryRequest, QueryResponse


class TestMessage:
    """Tests for Message model"""

    def test_message_creation_valid(self):
        """Test creating a valid message"""
        message = Message(role="user", content="Hello")
        assert message.role == "user"
        assert message.content == "Hello"

    def test_message_creation_assistant(self):
        """Test creating an assistant message"""
        message = Message(role="assistant", content="Hi there!")
        assert message.role == "assistant"
        assert message.content == "Hi there!"

    def test_message_missing_role(self):
        """Test that message requires role field"""
        with pytest.raises(ValidationError) as exc_info:
            Message(content="Hello")
        assert "role" in str(exc_info.value)

    def test_message_missing_content(self):
        """Test that message requires content field"""
        with pytest.raises(ValidationError) as exc_info:
            Message(role="user")
        assert "content" in str(exc_info.value)

    def test_message_empty_content(self):
        """Test message with empty content is valid"""
        message = Message(role="user", content="")
        assert message.content == ""

    def test_message_model_dump(self):
        """Test message serialization"""
        message = Message(role="user", content="Test")
        dumped = message.model_dump()
        assert dumped == {"role": "user", "content": "Test"}


class TestQueryRequest:
    """Tests for QueryRequest model"""

    def test_query_request_without_session(self):
        """Test creating query request without session_id"""
        request = QueryRequest(query="Hello")
        assert request.query == "Hello"
        assert request.session_id is None

    def test_query_request_with_session(self):
        """Test creating query request with session_id"""
        request = QueryRequest(query="Hello", session_id="session-123")
        assert request.query == "Hello"
        assert request.session_id == "session-123"

    def test_query_request_missing_query(self):
        """Test that query is required"""
        with pytest.raises(ValidationError) as exc_info:
            QueryRequest()
        assert "query" in str(exc_info.value)

    def test_query_request_empty_query(self):
        """Test query request with empty query"""
        request = QueryRequest(query="")
        assert request.query == ""

    def test_query_request_model_dump(self):
        """Test query request serialization"""
        request = QueryRequest(query="Test", session_id="123")
        dumped = request.model_dump()
        assert dumped == {"query": "Test", "session_id": "123"}


class TestQueryResponse:
    """Tests for QueryResponse model"""

    def test_query_response_creation(self):
        """Test creating a valid query response"""
        response = QueryResponse(response="Answer", session_id="session-123")
        assert response.response == "Answer"
        assert response.session_id == "session-123"

    def test_query_response_missing_response(self):
        """Test that response is required"""
        with pytest.raises(ValidationError) as exc_info:
            QueryResponse(session_id="session-123")
        assert "response" in str(exc_info.value)

    def test_query_response_missing_session_id(self):
        """Test that session_id is required"""
        with pytest.raises(ValidationError) as exc_info:
            QueryResponse(response="Answer")
        assert "session_id" in str(exc_info.value)

    def test_query_response_empty_values(self):
        """Test query response with empty strings"""
        response = QueryResponse(response="", session_id="")
        assert response.response == ""
        assert response.session_id == ""

    def test_query_response_model_dump(self):
        """Test query response serialization"""
        response = QueryResponse(response="Test answer", session_id="123")
        dumped = response.model_dump()
        assert dumped == {"response": "Test answer", "session_id": "123"}
