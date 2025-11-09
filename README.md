# Chatbot Application

An AI-powered chatbot application with a Next.js frontend and FastAPI backend, integrated with Ollama's gemma3:4b model.

## Features

- 🤖 **AI-Powered Conversations**: Uses Ollama gemma3:4b for intelligent responses
- 💬 **Conversation History**: Maintains context across multiple messages
- ⚡ **Real-time Streaming**: See responses as they're generated using Server-Sent Events (SSE)
- 🎨 **Modern UI**: Clean, responsive design with Tailwind CSS 4
- 🔄 **Session Management**: Persistent conversations within a session
- ✅ **Comprehensive Testing**: 86 tests with 100% backend coverage
- 📚 **Well-Documented**: Extensive inline documentation and guides

## Screenshots

### Welcome Screen
![Welcome Screen](screenshots/welcome-screen.png)

The clean, minimal interface greets users with a simple prompt: "What's on your mind today?"

### Active Conversation
![Active Conversation](screenshots/chat-conversation.png)

See the chatbot in action with real-time streaming responses. The interface displays user messages (right-aligned, blue) and assistant responses (left-aligned, gray) with smooth streaming as the AI generates its response.

## Tech Stack

### Backend
- **Python 3.10+**
- **FastAPI**: Modern, fast web framework
- **UV**: Fast Python package manager
- **Ollama**: Local LLM integration
- **Model**: gemma3:4b

### Frontend
- **Next.js 16**: React framework with App Router
- **TypeScript**: Type-safe JavaScript
- **Tailwind CSS 4**: Utility-first CSS framework
- **Server-Sent Events**: Real-time streaming

## Prerequisites

1. **Node.js**: Version 20.9.0 or higher (for Next.js 16)
   ```bash
   node --version  # Should be >= 20.9.0
   ```

2. **Python**: Version 3.10 or higher
   ```bash
   python --version  # Should be >= 3.10
   ```

3. **UV**: Python package manager
   ```bash
   # Install UV: https://docs.astral.sh/uv/getting-started/installation/
   # Verify installation:
   uv --version
   ```

4. **Ollama**: Must be running locally with gemma3:4b model
   ```bash
   # Install Ollama from https://ollama.com

   # Pull the model
   ollama pull gemma3:4b

   # Verify Ollama is running
   curl http://127.0.0.1:11434
   ```

## Project Structure

```
chatbot-stock/
├── backend/                  # FastAPI backend
│   ├── src/
│   │   ├── main.py          # FastAPI app with CORS
│   │   ├── models.py        # Pydantic models
│   │   ├── routers/
│   │   │   └── chat.py      # /query endpoint
│   │   └── services/
│   │       └── ollama_service.py  # Ollama integration
│   ├── main.py              # Server entry point
│   ├── api.http             # HTTP request examples
│   └── pyproject.toml       # Dependencies
│
└── frontend/                # Next.js frontend
    ├── app/
    │   ├── page.tsx         # Main page
    │   ├── layout.tsx       # Root layout
    │   └── globals.css      # Global styles
    ├── components/
    │   ├── ChatInterface.tsx    # Main chat component
    │   ├── MessageList.tsx      # Message display
    │   └── InputBox.tsx         # User input
    ├── types/
    │   └── chat.ts          # TypeScript types
    └── package.json
```

## Installation & Setup

### 1. Backend Setup

You can install dependencies using either **UV** (recommended) or **pip**.

#### Option A: Using UV (Recommended)

```bash
# Navigate to backend directory
cd backend

# Install dependencies (UV will create a virtual environment)
uv sync

# Start the backend server
uv run python main.py
```

#### Option B: Using pip

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start the backend server
python main.py
```

The backend will start on **http://localhost:8000**

**Backend Endpoints:**
- `GET /` - Health check
- `GET /health` - Health status
- `GET /docs` - API documentation (Swagger UI)
- `GET /redoc` - Alternative API documentation (ReDoc)
- `POST /query` - Send chat query (streaming SSE response)

### 2. Frontend Setup

**Important**: Ensure you have Node.js 20.9.0 or higher installed.

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```

The frontend will start on **http://localhost:3000**

## Usage

1. **Start Ollama** (if not already running):
   ```bash
   ollama serve
   ```

2. **Start the Backend**:
   ```bash
   cd backend
   uv run python main.py
   ```

3. **Start the Frontend**:
   ```bash
   cd frontend
   npm run dev
   ```

4. **Open your browser** and navigate to http://localhost:3000

5. **Start chatting!** Type your message and press Enter or click Send.

## API Examples

See `backend/api.http` for example HTTP requests you can use with tools like:
- VS Code REST Client extension
- IntelliJ HTTP Client
- curl/httpie

### Example: Send a query

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Hello, who are you?"}' \
  --no-buffer
```

### Example: Continue conversation

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Tell me more", "session_id": "your-session-id"}' \
  --no-buffer
```

## Configuration

### Backend Configuration

Edit `backend/src/services/ollama_service.py`:
```python
def __init__(self, base_url: str = "http://127.0.0.1:11434", model: str = "gemma3:4b"):
    self.base_url = base_url
    self.model = model
```

### Frontend Configuration

Edit `frontend/.env.local`:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Troubleshooting

### Node.js Version Error
If you see "Node.js version >=20.9.0 is required":
```bash
# Install Node.js 20+ using nvm
nvm install 20
nvm use 20
```

### Ollama Connection Error
If the backend can't connect to Ollama:
1. Verify Ollama is running: `curl http://127.0.0.1:11434`
2. Check if gemma3:4b is installed: `ollama list`
3. Pull the model if needed: `ollama pull gemma3:4b`

### CORS Errors
The backend is configured to allow all origins. If you still see CORS errors:
1. Check that the backend is running on http://localhost:8000
2. Verify `frontend/.env.local` has the correct API URL

## Development

### Backend Development

```bash
cd backend

# Run with auto-reload (already enabled in main.py)
uv run python main.py

# Add new dependencies with UV
uv add package-name

# Or with pip
pip install package-name
pip freeze > requirements.txt
```

### Frontend Development

```bash
cd frontend

# Run development server with hot reload
npm run dev

# Build for production
npm run build

# Start production server
npm start

# Lint code
npm run lint
```

## Testing

This project includes comprehensive test suites for both frontend and backend with **86 total tests** and **100% backend code coverage**.

### Quick Start - Run All Tests

```bash
# Backend tests (from project root)
cd backend && uv run pytest -v && cd ..

# Frontend tests (from project root)
cd frontend && npm test && cd ..
```

### Backend Tests (Python/Pytest)

**48 tests with 100% code coverage**

#### Prerequisites
```bash
cd backend

# Option A: Install with UV (recommended)
uv sync --group dev

# Option B: Install with pip
pip install -r requirements-dev.txt
```

#### Running Tests

```bash
# Run all tests
uv run pytest
# Or with pip: pytest

# Run with verbose output
uv run pytest -v

# Run specific test file
uv run pytest tests/test_models.py

# Run specific test
uv run pytest tests/test_models.py::TestMessage::test_message_creation_valid

# Run with coverage report (HTML)
uv run pytest --cov=src --cov-report=html
# View report: open htmlcov/index.html
```

#### Expected Output
```
================================ test session starts =================================
collected 48 items

tests/test_chat_router.py::TestQueryEndpoint::test_query_endpoint_with_new_session PASSED [  2%]
tests/test_chat_router.py::TestQueryEndpoint::test_query_endpoint_with_existing_session PASSED [  4%]
...
tests/test_integration.py::TestInputValidation::test_special_characters_in_query PASSED [100%]

================================ 48 passed in 3.18s ==================================

Name                             Stmts   Miss  Cover
----------------------------------------------------
src/main.py                         12      0   100%
src/models.py                       11      0   100%
src/routers/chat.py                 19      0   100%
src/services/ollama_service.py      51      0   100%
----------------------------------------------------
TOTAL                               93      0   100%
```

#### What's Tested
- **Models** (`test_models.py` - 15 tests): Pydantic validation, serialization
- **Ollama Service** (`test_ollama_service.py` - 13 tests): Session management, streaming, prompt building
- **Chat Router** (`test_chat_router.py` - 9 tests): API endpoints, SSE format, error handling
- **Integration** (`test_integration.py` - 11 tests): End-to-end flows, CORS, multi-session handling

### Frontend Tests (Jest/React Testing Library)

**38 tests covering all components**

#### Prerequisites
```bash
cd frontend

# Install dependencies (includes test dependencies)
npm install
```

#### Running Tests

```bash
# Run all tests (single run)
npm test

# Run in watch mode (auto-rerun on changes)
npm run test:watch

# Run with coverage report
npm run test:coverage
# View report: open coverage/lcov-report/index.html

# Run specific test file
npm test -- InputBox.test.tsx

# Run specific test by name
npm test -- -t "renders input field with placeholder"

# Update snapshots (if using)
npm test -- -u
```

#### Expected Output
```
PASS  components/__tests__/InputBox.test.tsx
  InputBox Component
    ✓ renders input field with placeholder (25 ms)
    ✓ allows typing in the input field (45 ms)
    ✓ calls onSendMessage when Enter key is pressed (38 ms)
    ...

PASS  components/__tests__/MessageList.test.tsx
  MessageList Component
    ✓ renders empty state when no messages and not loading (18 ms)
    ✓ renders user messages correctly (22 ms)
    ...

PASS  components/__tests__/ChatInterface.test.tsx
  ChatInterface Component
    ✓ renders initial welcome message (15 ms)
    ✓ sends a message and displays it (89 ms)
    ...

Test Suites: 3 passed, 3 total
Tests:       38 passed, 38 total
Snapshots:   0 total
Time:        1.727 s
```

#### What's Tested
- **InputBox** (`InputBox.test.tsx` - 11 tests): User input, keyboard events, validation, disabled state
- **MessageList** (`MessageList.test.tsx` - 17 tests): Message rendering, styling, loading indicator, empty states
- **ChatInterface** (`ChatInterface.test.tsx` - 10 tests): SSE processing, state management, API integration, error handling

### Test Configuration Files

**Backend:**
- `backend/pytest.ini` - Pytest configuration
- `backend/tests/conftest.py` - Shared fixtures and test setup

**Frontend:**
- `frontend/jest.config.js` - Jest configuration
- `frontend/jest.setup.js` - Test environment setup with polyfills

### Continuous Integration Example

```bash
#!/bin/bash
# Run both test suites

echo "Running backend tests..."
cd backend
uv run pytest -v || exit 1

echo "Running frontend tests..."
cd ../frontend
npm test || exit 1

echo "✅ All tests passed!"
```

### Troubleshooting Tests

**Backend Issues:**
```bash
# If pytest is not found
pip install -r requirements-dev.txt

# If import errors occur
export PYTHONPATH=.
pytest
```

**Frontend Issues:**
```bash
# If tests fail to run
rm -rf node_modules package-lock.json
npm install

# If tests timeout
npm test -- --testTimeout=10000
```

### Full Testing Documentation

For detailed testing instructions, troubleshooting, and best practices, see **[TESTING.md](./TESTING.md)**

## Documentation

### Code Documentation

All code is thoroughly documented with:

- **Backend (Python)**: Docstrings following PEP 257
  - Module-level documentation
  - Class and method docstrings with parameters and return types
  - Usage examples and error handling notes

- **Frontend (TypeScript)**: JSDoc comments
  - Component-level documentation
  - Props interface documentation
  - Function documentation with examples

### Architecture Documentation

See **[CLAUDE.md](./CLAUDE.md)** for:
- Project architecture overview
- Development commands
- API endpoints and SSE protocol
- Session management details
- Design patterns and data flow

### Testing Documentation

See **[TESTING.md](./TESTING.md)** for:
- Running tests (backend and frontend)
- Test structure and organization
- Writing new tests
- Troubleshooting common issues
- Coverage reports


## API Documentation

### Interactive API Docs

Once the backend is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### SSE Event Format

The `/query` endpoint streams responses using Server-Sent Events:

```typescript
// Session event (first)
{"type": "session", "session_id": "uuid"}

// Content chunks (multiple)
{"type": "chunk", "content": "word "}

// Completion event (last)
{"type": "done"}

// Error event (if error occurs)
{"type": "error", "message": "error description"}
```

## Environment Variables

### Backend

Optional configuration in `backend/.env`:
```env
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=gemma3:4b
```

### Frontend

Optional configuration in `frontend/.env.local`:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```


## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests to ensure everything works
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

## License

This project is for educational purposes.

## Credits

- **Ollama**: Local LLM runtime
- **FastAPI**: Backend framework
- **Next.js**: Frontend framework
- **Tailwind CSS**: Styling
- **Pytest**: Backend testing
- **Jest & React Testing Library**: Frontend testing
