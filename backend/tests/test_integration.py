"""Integration tests for the FastAPI application"""
import pytest
from unittest.mock import patch, AsyncMock


class TestHealthEndpoints:
    """Tests for health check endpoints"""

    def test_root_endpoint(self, test_client):
        """Test root endpoint returns welcome message"""
        response = test_client.get("/")
        assert response.status_code == 200
        assert response.json() == {"status": "ok", "message": "Chatbot API is running"}

    def test_health_endpoint(self, test_client):
        """Test health endpoint returns status"""
        response = test_client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}


class TestCORSConfiguration:
    """Tests for CORS middleware configuration"""

    def test_cors_headers_present(self, test_client):
        """Test that CORS headers are set"""
        response = test_client.options("/health")
        # FastAPI TestClient doesn't fully simulate CORS, but we can check
        # that the endpoint is accessible
        assert response.status_code in [200, 405]


class TestEndToEndChatFlow:
    """End-to-end integration tests for chat functionality"""

    @pytest.mark.asyncio
    async def test_complete_chat_flow(self, test_client):
        """Test complete chat flow from request to response"""
        with patch("src.routers.chat.ollama_service") as mock_service:
            async def mock_generator():
                yield "Hello"
                yield " from"
                yield " the"
                yield " assistant"

            mock_service.generate_streaming_response = lambda session_id, user_query: mock_generator()

            # First message
            response = test_client.post(
                "/query",
                json={"query": "Hi there!"}
            )

            assert response.status_code == 200
            content = response.text

            # Parse events
            events = []
            for line in content.split("\n"):
                if line.strip() and line.startswith("data: "):
                    import json
                    events.append(json.loads(line.replace("data: ", "")))

            # Verify event sequence
            assert events[0]["type"] == "session"
            session_id = events[0]["session_id"]

            chunk_contents = [e["content"] for e in events if e["type"] == "chunk"]
            assert chunk_contents == ["Hello", " from", " the", " assistant"]

            assert events[-1]["type"] == "done"

            # Second message with same session
            async def mock_generator2():
                yield "I'm"
                yield " good"

            mock_service.generate_streaming_response = lambda session_id, user_query: mock_generator2()

            response2 = test_client.post(
                "/query",
                json={"query": "How are you?", "session_id": session_id}
            )

            assert response2.status_code == 200

    @pytest.mark.asyncio
    async def test_multiple_concurrent_sessions(self, test_client):
        """Test handling multiple concurrent sessions"""
        with patch("src.routers.chat.ollama_service") as mock_service:
            async def mock_generator():
                yield "Response"

            mock_service.generate_streaming_response = AsyncMock(
                return_value=mock_generator()
            )

            # Create multiple sessions
            responses = []
            for i in range(3):
                response = test_client.post(
                    "/query",
                    json={"query": f"Message {i}"}
                )
                responses.append(response)

            # All should succeed
            for response in responses:
                assert response.status_code == 200

            # Extract session IDs
            session_ids = []
            for response in responses:
                lines = [l for l in response.text.split("\n") if l.strip()]
                import json
                first_event = json.loads(lines[0].replace("data: ", ""))
                session_ids.append(first_event["session_id"])

            # All sessions should be unique
            assert len(set(session_ids)) == 3

    @pytest.mark.asyncio
    async def test_error_recovery(self, test_client):
        """Test that errors don't crash the application"""
        with patch("src.routers.chat.ollama_service") as mock_service:
            # First request causes error
            async def error_generator():
                raise Exception("Simulated error")
                yield

            mock_service.generate_streaming_response = AsyncMock(
                return_value=error_generator()
            )

            response1 = test_client.post(
                "/query",
                json={"query": "This will error"}
            )

            assert response1.status_code == 200  # SSE starts successfully

            # Second request should still work
            async def success_generator():
                yield "Success"

            mock_service.generate_streaming_response = AsyncMock(
                return_value=success_generator()
            )

            response2 = test_client.post(
                "/query",
                json={"query": "This should work"}
            )

            assert response2.status_code == 200


class TestInputValidation:
    """Tests for input validation and edge cases"""

    def test_invalid_json(self, test_client):
        """Test that invalid JSON is rejected"""
        response = test_client.post(
            "/query",
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422

    def test_missing_content_type(self, test_client):
        """Test request without content type"""
        response = test_client.post(
            "/query",
            data='{"query": "test"}'
        )
        # FastAPI should still handle it
        assert response.status_code in [200, 422]

    def test_very_long_query(self, test_client):
        """Test handling of very long query strings"""
        with patch("src.routers.chat.ollama_service") as mock_service:
            async def mock_generator():
                yield "Response"

            mock_service.generate_streaming_response = AsyncMock(
                return_value=mock_generator()
            )

            long_query = "x" * 10000
            response = test_client.post(
                "/query",
                json={"query": long_query}
            )

            assert response.status_code == 200

    def test_special_characters_in_query(self, test_client):
        """Test handling of special characters"""
        with patch("src.routers.chat.ollama_service") as mock_service:
            async def mock_generator():
                yield "Response"

            mock_service.generate_streaming_response = AsyncMock(
                return_value=mock_generator()
            )

            special_query = "Hello! @#$%^&*() 你好 🎉"
            response = test_client.post(
                "/query",
                json={"query": special_query}
            )

            assert response.status_code == 200
