"""
Service layer for interacting with the Ollama API.

This module provides the OllamaService class which manages conversations,
maintains session state, and handles streaming responses from a locally
running Ollama instance.
"""

import httpx
import json
from typing import AsyncGenerator, List, Dict
from ..models import Message


class OllamaService:
    """
    Service for managing conversations with Ollama's local LLM API.

    This service handles:
    - Session-based conversation management
    - Conversation history tracking
    - Context-aware prompt building
    - Streaming responses from Ollama

    The service maintains in-memory session state, where each session
    contains a full conversation history to provide context for responses.

    Attributes:
        base_url: The base URL for the Ollama API
        model: The Ollama model identifier to use for generation
        sessions: Dictionary mapping session IDs to conversation histories

    Example:
        >>> service = OllamaService()
        >>> async for chunk in service.generate_streaming_response(
        ...     session_id='session-123',
        ...     user_query='Hello!'
        ... ):
        ...     print(chunk, end='')
    """

    def __init__(self, base_url: str = "http://127.0.0.1:11434", model: str = "gemma3:4b"):
        """
        Initialize the Ollama service.

        Args:
            base_url: The base URL where Ollama is running.
                     Default is local instance at http://127.0.0.1:11434
            model: The Ollama model to use for text generation.
                  Default is 'gemma3:4b'

        Note:
            Ollama must be running locally and the specified model must
            be pulled before using this service. Use 'ollama pull <model>'
            to download models.
        """
        self.base_url = base_url
        self.model = model
        self.sessions: Dict[str, List[Message]] = {}

    def get_conversation_history(self, session_id: str) -> List[Message]:
        """
        Retrieve the conversation history for a given session.

        Creates a new empty history if the session doesn't exist yet.

        Args:
            session_id: Unique identifier for the conversation session

        Returns:
            List of Message objects in chronological order

        Example:
            >>> history = service.get_conversation_history('session-123')
            >>> for msg in history:
            ...     print(f"{msg.role}: {msg.content}")
        """
        if session_id not in self.sessions:
            self.sessions[session_id] = []
        return self.sessions[session_id]

    def add_message(self, session_id: str, message: Message):
        """
        Add a message to the conversation history.

        Creates a new session if it doesn't exist. Messages are stored
        in chronological order to maintain conversation flow.

        Args:
            session_id: Unique identifier for the conversation session
            message: The Message object to add to the history

        Example:
            >>> msg = Message(role='user', content='Hello!')
            >>> service.add_message('session-123', msg)
        """
        if session_id not in self.sessions:
            self.sessions[session_id] = []
        self.sessions[session_id].append(message)

    def build_prompt(self, session_id: str, user_query: str) -> str:
        """
        Build a context-aware prompt including conversation history.

        Formats the conversation history into a structured prompt that
        includes previous exchanges, helping the model maintain context
        across multiple turns.

        The prompt format is:
            User: <previous user message>
            Assistant: <previous assistant response>
            ...
            User: <current query>
            Assistant:

        Args:
            session_id: Unique identifier for the conversation session
            user_query: The current user query to append

        Returns:
            Formatted prompt string including conversation context

        Example:
            >>> prompt = service.build_prompt('session-123', 'How are you?')
            >>> print(prompt)
            User: Hello
            Assistant: Hi there!
            User: How are you?
            Assistant:
        """
        history = self.get_conversation_history(session_id)

        # For new conversations, return the query directly
        if not history:
            return user_query

        # Build a context-aware prompt with history
        prompt_parts = []
        for msg in history:
            if msg.role == "user":
                prompt_parts.append(f"User: {msg.content}")
            else:
                prompt_parts.append(f"Assistant: {msg.content}")

        # Add current query and prepare for response
        prompt_parts.append(f"User: {user_query}")
        prompt_parts.append("Assistant:")

        return "\n".join(prompt_parts)

    async def generate_streaming_response(
        self,
        session_id: str,
        user_query: str
    ) -> AsyncGenerator[str, None]:
        """
        Generate a streaming response from Ollama.

        This method:
        1. Adds the user query to conversation history
        2. Builds a context-aware prompt
        3. Streams the response from Ollama in real-time
        4. Adds the complete response to conversation history

        The response is streamed chunk by chunk, allowing for real-time
        display in the UI. Each chunk is a small piece of text that should
        be concatenated to form the complete response.

        Args:
            session_id: Unique identifier for the conversation session
            user_query: The user's question or message

        Yields:
            str: Individual text chunks from the streaming response

        Raises:
            httpx.HTTPStatusError: If the Ollama API returns an error
            httpx.TimeoutException: If the request times out (60s default)

        Example:
            >>> full_response = ""
            >>> async for chunk in service.generate_streaming_response(
            ...     session_id='session-123',
            ...     user_query='Explain Python'
            ... ):
            ...     full_response += chunk
            ...     print(chunk, end='', flush=True)

        Note:
            This method modifies the conversation history by adding both
            the user query and the complete assistant response.
        """
        # Add user message to history
        self.add_message(session_id, Message(role="user", content=user_query))

        # Build prompt with conversation history for context
        prompt = self.build_prompt(session_id, user_query)

        # Prepare the request payload for Ollama API
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": True  # Enable streaming mode
        }

        full_response = ""

        # Use async HTTP client with 60 second timeout
        async with httpx.AsyncClient(timeout=60.0) as client:
            async with client.stream(
                "POST",
                f"{self.base_url}/api/generate",
                json=payload
            ) as response:
                # Raise exception if request failed
                response.raise_for_status()

                # Process each line of the streaming response
                async for line in response.aiter_lines():
                    if line.strip():
                        try:
                            # Parse JSON response from Ollama
                            data = json.loads(line)

                            # Extract and yield the response chunk
                            if "response" in data:
                                chunk = data["response"]
                                full_response += chunk
                                yield chunk

                            # Check if generation is complete
                            if data.get("done", False):
                                break
                        except json.JSONDecodeError:
                            # Skip malformed JSON lines
                            continue

        # Add complete assistant response to history
        self.add_message(session_id, Message(role="assistant", content=full_response))


# Global singleton instance for use throughout the application
ollama_service = OllamaService()
