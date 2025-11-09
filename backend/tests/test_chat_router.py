"""Unit tests for chat router endpoints"""
import pytest
import json
from unittest.mock import AsyncMock, patch
from src.models import QueryRequest


class TestQueryEndpoint:
    """Tests for /query endpoint"""

    @pytest.mark.asyncio
    async def test_query_endpoint_with_new_session(self, test_client):
        """Test query endpoint creates new session"""
        with patch("src.routers.chat.ollama_service") as mock_service:
            # Mock the streaming response
            async def mock_generator():
                yield "chunk1"
                yield "chunk2"

            mock_service.generate_streaming_response = AsyncMock(
                return_value=mock_generator()
            )

            response = test_client.post(
                "/query",
                json={"query": "Hello"}
            )

            assert response.status_code == 200
            assert response.headers["content-type"] == "text/event-stream; charset=utf-8"

    @pytest.mark.asyncio
    async def test_query_endpoint_with_existing_session(self, test_client):
        """Test query endpoint uses existing session_id"""
        with patch("src.routers.chat.ollama_service") as mock_service:
            async def mock_generator():
                yield "response"

            mock_service.generate_streaming_response = AsyncMock(
                return_value=mock_generator()
            )

            response = test_client.post(
                "/query",
                json={"query": "Hello", "session_id": "existing-session-123"}
            )

            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_query_endpoint_streaming_format(self, test_client):
        """Test SSE format of streaming response"""
        with patch("src.routers.chat.ollama_service") as mock_service:
            async def mock_generator():
                yield "Hello"
                yield " World"

            mock_service.generate_streaming_response = lambda session_id, user_query: mock_generator()

            response = test_client.post(
                "/query",
                json={"query": "Test"}
            )

            content = response.text
            lines = [line for line in content.split("\n") if line.strip()]

            # Should have session, chunks, and done events
            assert len(lines) >= 3

            # First event should be session
            first_event = json.loads(lines[0].replace("data: ", ""))
            assert first_event["type"] == "session"
            assert "session_id" in first_event

            # Last event should be done
            last_event = json.loads(lines[-1].replace("data: ", ""))
            assert last_event["type"] == "done"

    @pytest.mark.asyncio
    async def test_query_endpoint_chunks_format(self, test_client):
        """Test chunk events contain correct structure"""
        with patch("src.routers.chat.ollama_service") as mock_service:
            async def mock_generator():
                yield "Test"
                yield " Response"

            mock_service.generate_streaming_response = lambda session_id, user_query: mock_generator()

            response = test_client.post(
                "/query",
                json={"query": "Hello"}
            )

            content = response.text
            lines = [line for line in content.split("\n") if line.strip()]

            # Parse chunk events (skip session and done)
            chunk_events = []
            for line in lines[1:-1]:  # Skip first (session) and last (done)
                event = json.loads(line.replace("data: ", ""))
                if event["type"] == "chunk":
                    chunk_events.append(event)

            assert len(chunk_events) == 2
            assert chunk_events[0]["content"] == "Test"
            assert chunk_events[1]["content"] == " Response"

    @pytest.mark.asyncio
    async def test_query_endpoint_error_handling(self, test_client):
        """Test error handling in streaming response"""
        with patch("src.routers.chat.ollama_service") as mock_service:
            async def mock_generator():
                raise Exception("Test error")
                yield  # Make it a generator

            mock_service.generate_streaming_response = lambda session_id, user_query: mock_generator()

            response = test_client.post(
                "/query",
                json={"query": "Hello"}
            )

            content = response.text
            lines = [line for line in content.split("\n") if line.strip()]

            # Should have session and error events
            error_found = False
            for line in lines:
                event = json.loads(line.replace("data: ", ""))
                if event["type"] == "error":
                    error_found = True
                    assert "message" in event
                    assert "Test error" in event["message"]

            assert error_found

    @pytest.mark.asyncio
    async def test_query_endpoint_missing_query(self, test_client):
        """Test endpoint rejects request without query"""
        response = test_client.post(
            "/query",
            json={}
        )

        assert response.status_code == 422  # Validation error

    @pytest.mark.asyncio
    async def test_query_endpoint_empty_query(self, test_client):
        """Test endpoint accepts empty query string"""
        with patch("src.routers.chat.ollama_service") as mock_service:
            async def mock_generator():
                yield "response"

            mock_service.generate_streaming_response = AsyncMock(
                return_value=mock_generator()
            )

            response = test_client.post(
                "/query",
                json={"query": ""}
            )

            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_query_endpoint_response_headers(self, test_client):
        """Test SSE response headers are set correctly"""
        with patch("src.routers.chat.ollama_service") as mock_service:
            async def mock_generator():
                yield "test"

            mock_service.generate_streaming_response = AsyncMock(
                return_value=mock_generator()
            )

            response = test_client.post(
                "/query",
                json={"query": "Test"}
            )

            assert response.headers["content-type"] == "text/event-stream; charset=utf-8"
            assert response.headers["cache-control"] == "no-cache"
            assert response.headers["x-accel-buffering"] == "no"

    @pytest.mark.asyncio
    async def test_query_endpoint_session_id_persistence(self, test_client):
        """Test that session_id is returned in first event"""
        with patch("src.routers.chat.ollama_service") as mock_service:
            async def mock_generator():
                yield "response"

            mock_service.generate_streaming_response = AsyncMock(
                return_value=mock_generator()
            )

            test_session_id = "test-session-123"
            response = test_client.post(
                "/query",
                json={"query": "Hello", "session_id": test_session_id}
            )

            content = response.text
            lines = [line for line in content.split("\n") if line.strip()]

            first_event = json.loads(lines[0].replace("data: ", ""))
            assert first_event["type"] == "session"
            assert first_event["session_id"] == test_session_id
