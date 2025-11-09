# Product Requirements Document (PRD)
## AI Chatbot Application

**Version:** 1.0
**Last Updated:** 2025-11-08
**Status:** Implemented

---

## 1. Initial Project Prompt

The following was the original prompt used to generate this project:

> I want to create chatbot application,
> the application ui will have nice UI with input to enter query to the chat , with title welcome to the chat bot UI, implement the frontend with next js
>
> the backend will recieve the user query and will send the prompt to ollama locally model,
> you can have the api references here - https://docs.ollama.com/api
>
> the model is up and runing and serve on http://127.0.0.1:11434
> the backend should be wrriten in python , use uv as package managment and the fastApi for the api,
> you should have one endpoint /query which accepts in the body query
>
> follow the best practices for coding, and separarion for backend and fronent

---

## 2. Product Overview

### 2.1 Vision
An AI-powered chatbot application that provides conversational AI capabilities through a modern web interface, leveraging local LLM inference via Ollama.

### 2.2 Goals
- Provide real-time streaming responses for better user experience
- Maintain conversation context across multiple turns
- Offer a clean, responsive UI for chat interactions
- Run entirely locally without external API dependencies

### 2.3 Target Users
- Developers testing local LLM integrations
- Users wanting private, local AI chat capabilities
- Teams building proof-of-concepts for AI applications

---

## 3. Technical Architecture

### 3.1 Technology Stack

**Frontend:**
- Framework: Next.js 16
- Language: TypeScript
- Styling: Tailwind CSS 4
- UI Components: React (Client Components)

**Backend:**
- Language: Python 3.10+
- Framework: FastAPI
- Package Manager: UV
- HTTP Client: httpx (async)
- Server: Uvicorn

**AI/LLM:**
- Platform: Ollama
- Model: gemma3:4b
- Local Instance: http://127.0.0.1:11434

### 3.2 System Architecture

```
┌─────────────────┐         ┌─────────────────┐         ┌─────────────────┐
│                 │         │                 │         │                 │
│  Next.js        │   SSE   │  FastAPI        │  HTTP   │  Ollama         │
│  Frontend       ├────────>│  Backend        ├────────>│  (gemma3:4b)    │
│  (Port 3000)    │<────────┤  (Port 8000)    │<────────┤  (Port 11434)   │
│                 │         │                 │         │                 │
└─────────────────┘         └─────────────────┘         └─────────────────┘
```

---

## 4. Functional Requirements

### 4.1 Frontend Requirements

**FR-1: Chat Interface**
- Display conversation history in chronological order
- Show user messages and assistant responses distinctly
- Auto-scroll to latest message

**FR-2: Input Component**
- Text input field for user queries
- Send button to submit messages
- Disable input during message processing
- Clear input after successful submission

**FR-3: Streaming Display**
- Display assistant responses as they stream in real-time
- Update message content incrementally as chunks arrive
- Show loading state while waiting for response

**FR-4: Session Management**
- Maintain session ID throughout conversation
- Send session ID with subsequent requests
- Preserve conversation context on page refresh (future enhancement)

### 4.2 Backend Requirements

**FR-5: Query Endpoint**
- Endpoint: `POST /query`
- Accept JSON body with `query` and optional `session_id`
- Return Server-Sent Events (SSE) stream
- Handle concurrent requests

**FR-6: Session Management**
- Generate unique session IDs for new conversations
- Store conversation history per session in memory
- Include conversation context in Ollama prompts
- Return session ID in first SSE event

**FR-7: Ollama Integration**
- Connect to local Ollama instance (http://127.0.0.1:11434)
- Use `/api/generate` endpoint for streaming
- Stream response chunks back to client
- Handle Ollama connection errors gracefully

**FR-8: Context Building**
- Maintain conversation history (user + assistant messages)
- Format history as context for subsequent queries
- Include relevant context in prompts to Ollama

**FR-9: Health Checks**
- Provide `/` endpoint returning service status
- Provide `/health` endpoint for monitoring

### 4.3 SSE Protocol Requirements

**FR-10: Event Types**
- `session`: Contains session_id (sent first)
- `chunk`: Contains partial response content
- `done`: Signals completion
- `error`: Contains error message if failure occurs

**FR-11: Event Format**
```
event: <event_type>
data: <json_data>

```

---

## 5. Non-Functional Requirements

### 5.1 Performance
- **NFR-1:** Response streaming latency < 500ms for first chunk
- **NFR-2:** Support at least 10 concurrent chat sessions
- **NFR-3:** Frontend should update UI within 50ms of receiving chunk

### 5.2 Reliability
- **NFR-4:** Handle Ollama service unavailability gracefully
- **NFR-5:** Provide meaningful error messages to users
- **NFR-6:** Backend should not crash on malformed requests

### 5.3 Usability
- **NFR-7:** Clean, modern UI with dark theme
- **NFR-8:** Responsive design for desktop and tablet
- **NFR-9:** Clear visual distinction between user and assistant messages

### 5.4 Maintainability
- **NFR-10:** Follow separation of concerns (routers, services, models)
- **NFR-11:** Use type hints in Python code
- **NFR-12:** Use TypeScript for type safety in frontend
- **NFR-13:** Include API documentation (FastAPI auto-docs)

### 5.5 Security
- **NFR-14:** Enable CORS for development
- **NFR-15:** Validate input lengths to prevent abuse
- **NFR-16:** No sensitive data logging

---

## 6. API Specification

### 6.1 POST /query

**Request:**
```json
{
  "query": "string (required)",
  "session_id": "string (optional)"
}
```

**Response:** Server-Sent Events (SSE) stream

**Event Sequence:**
1. Session event:
   ```
   event: session
   data: {"session_id": "uuid-string"}
   ```

2. Multiple chunk events:
   ```
   event: chunk
   data: {"content": "partial response text"}
   ```

3. Done event:
   ```
   event: done
   data: {}
   ```

**Error Response:**
```
event: error
data: {"error": "error message"}
```

### 6.2 GET /health

**Response:**
```json
{
  "status": "healthy"
}
```

---

## 7. Data Models

### 7.1 Backend Models

**Message:**
```python
class Message:
    role: str  # "user" | "assistant"
    content: str
```

**QueryRequest:**
```python
class QueryRequest:
    query: str
    session_id: Optional[str] = None
```

**QueryResponse:**
```python
class QueryResponse:
    response: str
    session_id: str
```

### 7.2 Frontend Types

**Message:**
```typescript
interface Message {
  role: 'user' | 'assistant';
  content: string;
}
```

**ChatResponse:**
```typescript
interface ChatResponse {
  type: 'session' | 'chunk' | 'done' | 'error';
  session_id?: string;
  content?: string;
  error?: string;
}
```

---

## 8. User Stories

**US-1:** As a user, I want to send messages to the chatbot so that I can have a conversation.

**US-2:** As a user, I want to see responses appear in real-time so that I know the system is processing my query.

**US-3:** As a user, I want the chatbot to remember previous messages in the conversation so that responses are contextually relevant.

**US-4:** As a user, I want a clean, easy-to-use interface so that I can focus on the conversation.

**US-5:** As a developer, I want to run the entire system locally so that I don't depend on external services.

---

## 9. Development Requirements

### 9.1 Prerequisites
- **Node.js:** >= 20.9.0
- **Python:** >= 3.10
- **UV:** Latest version
- **Ollama:** Running locally with gemma3:4b model

### 9.2 Setup Commands

**Backend:**
```bash
cd backend
uv sync
uv run python main.py
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

### 9.3 Environment Variables

**Frontend (.env.local):**
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## 10. Future Enhancements

### 10.1 Planned Features
- **P1:** Persistent session storage (database)
- **P2:** Multi-model support (switch between models)
- **P3:** Conversation history export
- **P4:** User authentication
- **P5:** Message editing and regeneration
- **P6:** Code syntax highlighting in responses
- **P7:** Mobile responsive design improvements
- **P8:** Dark/light theme toggle
- **P9:** Conversation search functionality
- **P10:** Rate limiting and request throttling

### 10.2 Technical Improvements
- **T1:** Add comprehensive test coverage (unit + integration)
- **T2:** Implement proper logging and monitoring
- **T3:** Add Redis for session storage
- **T4:** Containerize with Docker
- **T5:** Add CI/CD pipeline
- **T6:** Performance benchmarking
- **T7:** Error tracking (e.g., Sentry)

---

## 11. Success Metrics

### 11.1 Technical Metrics
- Response time (time to first chunk) < 500ms
- Successful response rate > 99%
- Zero crashes during normal operation
- API documentation completeness: 100%

### 11.2 User Experience Metrics
- Message delivery success rate: 100%
- UI responsiveness: < 100ms for user interactions
- Conversation context accuracy: Manual validation

---

## 12. Constraints and Assumptions

### 12.1 Constraints
- Ollama must be running locally
- gemma3:4b model must be pulled
- No external API dependencies allowed
- Sessions stored in memory (lost on restart)

### 12.2 Assumptions
- Users have stable internet for downloading dependencies
- Users are running on Unix-like systems or Windows with WSL
- Single-user deployment (not multi-tenant)
- Development environment only (not production-ready)

---

## 13. Risks and Mitigations

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| Ollama service down | High | Medium | Add health checks, graceful error handling |
| Memory leak from session storage | Medium | Low | Implement session TTL and cleanup |
| Large conversation history | Medium | Medium | Limit context window size |
| Concurrent request handling | Low | Low | FastAPI handles concurrency well |

---

## Appendix

### A. References
- [Ollama API Documentation](https://docs.ollama.com/api)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Next.js Documentation](https://nextjs.org/docs)
- [UV Package Manager](https://docs.astral.sh/uv/)

### B. Version History
| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2025-11-08 | Initial PRD based on implemented project |
