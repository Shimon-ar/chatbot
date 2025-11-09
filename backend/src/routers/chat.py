"""
Chat router for handling query endpoints.

This module defines the API routes for the chatbot, implementing Server-Sent
Events (SSE) for real-time streaming responses from the language model.
"""

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from ..models import QueryRequest
from ..services.ollama_service import ollama_service
import uuid
import json

# Create router instance for chat-related endpoints
router = APIRouter()


@router.post("/query")
async def query_chat(request: QueryRequest):
    """
    Handle chat query with real-time streaming response.

    This endpoint processes user queries and returns responses as Server-Sent
    Events (SSE), enabling real-time streaming of the AI's response. The
    endpoint maintains session state to provide context across multiple queries.

    **SSE Event Types:**

    1. `session` - Sent first, contains the session ID
       ```json
       {"type": "session", "session_id": "uuid-string"}
       ```

    2. `chunk` - Streamed response fragments
       ```json
       {"type": "chunk", "content": "text fragment"}
       ```

    3. `done` - Signals completion of response
       ```json
       {"type": "done"}
       ```

    4. `error` - Error information if something fails
       ```json
       {"type": "error", "message": "error description"}
       ```

    Args:
        request: QueryRequest containing:
            - query: The user's question or message
            - session_id: Optional session ID for conversation continuity

    Returns:
        StreamingResponse: SSE stream with response chunks

    Raises:
        No explicit exceptions are raised; errors are sent as SSE events

    Example:
        Request:
        ```bash
        curl -X POST http://localhost:8000/query \\
          -H "Content-Type: application/json" \\
          -d '{"query": "Hello!", "session_id": "optional-id"}' \\
          --no-buffer
        ```

        Response (SSE format):
        ```
        data: {"type": "session", "session_id": "abc-123"}

        data: {"type": "chunk", "content": "Hello"}

        data: {"type": "chunk", "content": "! How"}

        data: {"type": "chunk", "content": " can I help?"}

        data: {"type": "done"}
        ```

    Note:
        - The endpoint never closes the connection until the response is complete
        - Headers are set to prevent buffering for real-time streaming
        - A new session ID is generated if not provided in the request
    """
    # Generate new session ID if not provided, enabling session continuity
    session_id = request.session_id or str(uuid.uuid4())

    async def event_generator():
        """
        Generate Server-Sent Events for streaming response.

        This inner async generator function handles the SSE protocol,
        yielding formatted events as they become available from the LLM.

        Yields:
            str: SSE-formatted event strings with 'data:' prefix

        Note:
            All events are JSON-encoded and follow the SSE format:
            "data: <json>\n\n"
        """
        try:
            # Send session_id first so client can track the conversation
            yield f"data: {json.dumps({'type': 'session', 'session_id': session_id})}\n\n"

            # Stream the response chunks from Ollama
            async for chunk in ollama_service.generate_streaming_response(
                session_id=session_id,
                user_query=request.query
            ):
                # Send each chunk as a separate SSE event
                yield f"data: {json.dumps({'type': 'chunk', 'content': chunk})}\n\n"

            # Send completion signal to indicate streaming is done
            yield f"data: {json.dumps({'type': 'done'})}\n\n"

        except Exception as e:
            # Send error as SSE event instead of raising exception
            # This keeps the SSE connection alive and informs the client
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",  # SSE content type
        headers={
            "Cache-Control": "no-cache",      # Prevent caching of stream
            "Connection": "keep-alive",        # Keep connection open
            "X-Accel-Buffering": "no"         # Disable nginx buffering if behind proxy
        }
    )
