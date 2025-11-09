"""
Data models for the chatbot API.

This module defines Pydantic models used throughout the application for
request/response validation and data serialization.
"""

from pydantic import BaseModel, Field
from typing import Optional, List


class Message(BaseModel):
    """
    Represents a single message in a conversation.

    Messages are the fundamental unit of conversation, representing either
    user input or assistant responses. They are stored in the conversation
    history to maintain context.

    Attributes:
        role: The sender of the message, either 'user' or 'assistant'
        content: The text content of the message

    Example:
        >>> user_msg = Message(role='user', content='Hello!')
        >>> assistant_msg = Message(role='assistant', content='Hi there!')
    """
    role: str = Field(
        ...,
        description="Message sender role: 'user' for human input, 'assistant' for AI response"
    )
    content: str = Field(
        ...,
        description="The text content of the message"
    )


class QueryRequest(BaseModel):
    """
    Request model for the /query endpoint.

    This model represents a user's chat query along with optional session
    information for maintaining conversation context across multiple requests.

    Attributes:
        query: The user's question or message to send to the chatbot
        session_id: Optional session identifier for conversation continuity.
                   If None, a new session will be created.

    Example:
        >>> # New conversation
        >>> request = QueryRequest(query='What is Python?')
        >>>
        >>> # Continuing existing conversation
        >>> request = QueryRequest(
        ...     query='Tell me more',
        ...     session_id='abc-123'
        ... )
    """
    query: str = Field(
        ...,
        description="The user's query text to send to the chatbot",
        min_length=0
    )
    session_id: Optional[str] = Field(
        None,
        description="Optional session ID for conversation continuity"
    )


class QueryResponse(BaseModel):
    """
    Response model for the /query endpoint.

    This model represents the complete response from the chatbot after
    processing a user query. Note that this is used for documentation
    purposes; the actual API uses Server-Sent Events (SSE) for streaming.

    Attributes:
        response: The complete response text from the assistant
        session_id: The session ID for this conversation, either provided
                   by the client or newly generated

    Example:
        >>> response = QueryResponse(
        ...     response='Python is a programming language',
        ...     session_id='abc-123'
        ... )
    """
    response: str = Field(
        ...,
        description="The chatbot's response text"
    )
    session_id: str = Field(
        ...,
        description="Session ID for conversation tracking"
    )
