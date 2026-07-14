# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AI Customer Support Agent - A full-stack FastAPI chatbot with React frontend. Uses local LLM (Ollama), RAG-powered knowledge base, web search, and real-time WebSocket support.

## Commands

```bash
# Navigate to project root
cd ai-customer-support-agent

# Start Ollama server (required)
ollama serve

# Run the FastAPI backend
uvicorn app.main:app --reload

# Or with fastapi CLI
fastapi dev app/main.py

# Frontend (separate terminal)
cd frontend
npm install
npm run dev
```

## Architecture

### Backend (`app/`)

```
app/
├── main.py       # FastAPI app entry point, CORS, rate limiting, lifespan
├── agent.py      # Core agent: guards, escalation, RAG, web search, LLM
├── database.py   # SQLite connection
├── memory.py     # Conversation history + cleanup
├── escalation.py # Keyword-based escalation detection
├── tickets.py    # Ticket CRUD + cleanup
├── prompts.py    # System prompt templates
├── rag.py        # FAISS RAG with PDF + TXT support
├── websearch.py  # DuckDuckGo search
├── guards.py     # Input/output content safety
├── logging.py    # Structured logging with rotation
└── ratelimit.py  # Rate limiting (slowapi)
```

### Frontend (`frontend/`)

```
frontend/
├── src/
│   ├── App.tsx           # Main app with chat logic
│   ├── main.tsx          # Entry point
│   ├── index.css         # Tailwind + custom styles
│   ├── lib/api.ts        # API client
│   └── components/
│       ├── Header.tsx      # Header with API status
│       ├── ChatArea.tsx    # Message display
│       ├── ChatInput.tsx   # Input with send button
│       └── TicketsPanel.tsx # Ticket management
└── package.json           # React 19 + TypeScript + Vite + Tailwind
```

### Data Flow

1. **Request** → `POST /chat` endpoint
2. **Input Guard** → `app/guards.py` filters inappropriate content
3. **Escalation Check** → `app/escalation.py` checks keywords
4. **Knowledge Retrieval** → `app/rag.py` searches FAISS index
5. **Web Search** → `app/websearch.py` searches DuckDuckGo if needed
6. **History** → `app/memory.py` loads from SQLite
7. **LLM Call** → `app/agent.py` calls Ollama
8. **Output Guard** → `app/guards.py` filters response
9. **Response** → Returns with metadata

### Database Schema

- **conversations**: id, session_id, role, content, created_at
- **tickets**: id, session_id, issue, status, created_at

## API Endpoints

### Core

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Basic health check |
| `GET` | `/ready` | Readiness check (DB + RAG) |
| `POST` | `/chat` | Send chat message |
| `GET` | `/chat/{session_id}` | Get history (?limit&offset) |
| `DELETE` | `/chat/{session_id}` | Delete session |
| `GET` | `/tickets` | List all tickets |
| `GET` | `/tickets/{id}` | Get single ticket |
| `PATCH` | `/tickets/{id}` | Update status |
| `WS` | `/ws/chat` | Real-time chat |

### Admin

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/stats` | Database statistics |
| `POST` | `/cleanup` | Trigger cleanup |

## API Response Format

```json
{
  "response": "Hello! How can I help?",
  "session_id": "abc123",
  "message_id": "msg_abc123def456",
  "timestamp": "2026-06-11T16:30:00Z",
  "sources": ["faq.txt"],
  "escalated": false,
  "processing_time_ms": 1500
}
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OLLAMA_BASE_URL` | `http://localhost:11434/v1` | Ollama API |
| `MODEL_NAME` | `minimax-m2.5:cloud` | LLM model |
| `SESSION_RETENTION_DAYS` | `30` | Conversation retention |
| `TICKET_RETENTION_DAYS` | `90` | Ticket retention |
| `RATE_LIMIT` | `10/minute` | Default rate limit |
| `CHAT_RATE_LIMIT` | `30/minute` | Chat rate limit |
| `CORS_ORIGINS` | `localhost:3000` | Allowed origins |

## Knowledge Base

Documents in `data/docs/` are indexed at startup:
- **TXT files** → Direct text extraction
- **PDF files** → Text via pypdf
- Chunked to ~500 chars, indexed with FAISS + all-MiniLM-L6-v2

## WebSocket Protocol

Client → Server:
```json
{"session_id": "abc", "message": "Hello"}
```

Server → Client:
```json
{"type": "metadata", "data": {"session_id": "abc", "status": "processing"}}
{"type": "message", "data": {"response": "...", "message_id": "..."}}
{"type": "error", "data": {"message": "..."}}
```

## Design System

Frontend uses dark theme with gold accents:

- **bg-primary**: `#0c0d11`
- **bg-secondary**: `#15171d`
- **accent-gold**: `#d4a853`
- **success**: `#34d399`
- **error**: `#f87171`

Fonts: Playfair Display (display), DM Sans (body)