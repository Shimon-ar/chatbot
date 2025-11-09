"""
Main FastAPI application module.

This module initializes and configures the FastAPI application, including
middleware setup, router registration, and health check endpoints.

The application serves as a backend API for a chatbot powered by Ollama,
providing streaming chat responses via Server-Sent Events (SSE).
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import chat

# Create FastAPI application instance with metadata
app = FastAPI(
    title="Chatbot API",
    description="Backend API for chatbot with Ollama integration",
    version="1.0.0",
    docs_url="/docs",      # Swagger UI at /docs
    redoc_url="/redoc",    # ReDoc at /redoc
)

# Configure CORS middleware to allow cross-origin requests
# This enables the frontend (running on a different port/domain) to
# communicate with the backend API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],         # Allow all origins (configure for production)
    allow_credentials=True,      # Allow cookies and auth headers
    allow_methods=["*"],         # Allow all HTTP methods (GET, POST, etc.)
    allow_headers=["*"],         # Allow all headers
)

# Register chat router with all query-related endpoints
# All routes from chat.router will be available at the root level
# and tagged as "chat" in the API documentation
app.include_router(chat.router, tags=["chat"])


@app.get("/")
async def root():
    """
    Root endpoint providing basic API status.

    This endpoint can be used to verify that the API is running and accessible.
    It's useful for simple health checks and monitoring.

    Returns:
        dict: Status information with:
            - status: "ok" indicating the API is operational
            - message: Human-readable status message

    Example:
        ```bash
        curl http://localhost:8000/
        ```

        Response:
        ```json
        {
            "status": "ok",
            "message": "Chatbot API is running"
        }
        ```
    """
    return {"status": "ok", "message": "Chatbot API is running"}


@app.get("/health")
async def health():
    """
    Health check endpoint for monitoring and load balancers.

    This endpoint follows common health check patterns and can be used
    by orchestration systems (Kubernetes, Docker Compose, etc.) or
    monitoring tools to verify service availability.

    Returns:
        dict: Health status with:
            - status: "healthy" when the service is operational

    Example:
        ```bash
        curl http://localhost:8000/health
        ```

        Response:
        ```json
        {
            "status": "healthy"
        }
        ```

    Note:
        In production, this could be extended to check:
        - Database connectivity
        - External service availability (Ollama)
        - Resource usage metrics
    """
    return {"status": "healthy"}
