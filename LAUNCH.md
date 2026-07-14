# AI Customer Support Agent - Launch Guide

A full-stack AI customer support chatbot with RAG, web search, and real-time capabilities.

---

## 🚀 Quick Start

### Prerequisites

- Node.js 18+
- Python 3.11+
- Ollama installed and running

### 1. Start the Backend

```bash
# Navigate to project root
cd ai-customer-support-agent

# Start Ollama (in separate terminal)
ollama serve

# Install Python dependencies (if needed)
uv pip install -r requirements.txt

# Start the FastAPI backend
uvicorn app.main:app --reload
```

The API will be available at **http://localhost:8000**

### 2. Start the Frontend

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will be available at **http://localhost:3000**

---

## 📁 Project Structure

```
ai-customer-support-agent/
├── app/                      # Backend
│   ├── main.py              # FastAPI app entry point
│   ├── agent.py             # Core agent logic
│   ├── database.py          # SQLite connection
│   ├── memory.py            # Conversation history
│   ├── escalation.py         # Escalation detection
│   ├── tickets.py           # Support ticket CRUD
│   ├── prompts.py           # System prompts
│   ├── rag.py               # FAISS RAG for knowledge base
│   ├── websearch.py         # DuckDuckGo search
│   ├── guards.py            # Input/output safety guards
│   ├── logging.py           # Structured logging
│   └── ratelimit.py         # Rate limiting
├── data/docs/               # Knowledge base documents
│   ├── faq.txt
│   ├── refund_policy.txt
│   └── cancer_faq.pdf
├── frontend/                # React 19 + TypeScript + Vite
│   ├── src/
│   │   ├── App.tsx          # Main app component
│   │   ├── components/      # UI components
│   │   │   ├── Header.tsx
│   │   │   ├── ChatArea.tsx
│   │   │   ├── ChatInput.tsx
│   │   │   └── TicketsPanel.tsx
│   │   └── lib/api.ts       # API client
│   └── package.json
├── CLAUDE.md                # Claude Code guidance
├── DESIGN.md                # Design system
├── LAUNCH.md               # This file
└── pyproject.toml          # Python dependencies
```

---

## 🔌 API Endpoints

### Core Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Basic health check |
| `GET` | `/ready` | Readiness check (DB + RAG index) |
| `POST` | `/chat` | Send chat message |
| `GET` | `/chat/{session_id}` | Get chat history |
| `DELETE` | `/chat/{session_id}` | Delete session |
| `GET` | `/tickets` | Get all tickets |
| `GET` | `/tickets/{id}` | Get single ticket |
| `PATCH` | `/tickets/{id}` | Update ticket status |
| `WS` | `/ws/chat` | WebSocket chat |

### Admin Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/stats` | Database statistics |
| `POST` | `/cleanup` | Trigger data cleanup |

### Chat Response Format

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

---

## ⚙️ Environment Variables

### Backend

| Variable | Default | Description |
|----------|---------|-------------|
| `OLLAMA_BASE_URL` | `http://localhost:11434/v1` | Ollama API endpoint |
| `MODEL_NAME` | `minimax-m2.5:cloud` | LLM model to use |
| `SESSION_RETENTION_DAYS` | `30` | Days to keep conversations |
| `TICKET_RETENTION_DAYS` | `90` | Days to keep resolved tickets |
| `RATE_LIMIT` | `10/minute` | Default rate limit |
| `CHAT_RATE_LIMIT` | `30/minute` | Chat endpoint rate limit |
| `CORS_ORIGINS` | `http://localhost:3000` | Allowed frontend origins |

---

## 🎨 Design System

Following DESIGN.md:

### Colors

| Token | Hex | Usage |
|-------|-----|-------|
| `bg-primary` | `#0c0d11` | Page background |
| `bg-secondary` | `#15171d` | Card surfaces |
| `bg-tertiary` | `#1c1e26` | Input backgrounds |
| `accent-gold` | `#d4a853` | Primary actions |
| `accent-gold-light` | `#e8c87a` | Hover states |
| `text-primary` | `#f4f4f5` | Headings, values |
| `text-secondary` | `#a1a1aa` | Body text |
| `text-muted` | `#71717a` | Labels, hints |
| `border` | `#2a2d38` | Card borders |
| `success` | `#34d399` | API online |
| `error` | `#f87171` | Errors |
| `warning` | `#fbbf24` | Rate limit |

### Typography

| Role | Font | Size |
|------|------|------|
| Display | Playfair Display | 20-24px |
| Headings | DM Sans | 16-20px |
| Body | DM Sans | 14px |
| Labels | DM Sans | 12px |

---

## 🛡️ Features Implemented

### Backend

- ✅ RAG-powered knowledge base (TXT + PDF support)
- ✅ DuckDuckGo web search
- ✅ Input/Output content guards
- ✅ Rate limiting
- ✅ Structured logging with file rotation
- ✅ Session cleanup
- ✅ Ticket management
- ✅ Response metadata
- ✅ WebSocket support
- ✅ CORS enabled

### Frontend

- ✅ Dark theme with gold accents
- ✅ Real-time chat interface
- ✅ API status indicator
- ✅ Loading states
- ✅ Error handling
- ✅ Ticket management panel
- ✅ Responsive design

---

## 📝 Adding Documents to Knowledge Base

Place files in `data/docs/`:

```
data/docs/
├── faq.txt              → ✓ Supported
├── refund_policy.txt    → ✓ Supported
└── any_document.pdf     → ✓ Supported (PDF)
```

Restart the backend to re-index.

---

## 🧪 Testing

### Test API

```bash
# Health check
curl http://localhost:8000/health

# Send a message
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"session_id": "test", "message": "Hello"}'

# Get tickets
curl http://localhost:8000/tickets
```

### Test Frontend

1. Open http://localhost:3000
2. Type a message and send
3. Verify response appears
4. Click "Tickets" to view support tickets

---

## 🔧 Troubleshooting

### Backend Issues

| Issue | Solution |
|-------|----------|
| Ollama connection error | Ensure `ollama serve` is running |
| RAG index build fails | Check `data/docs/` has valid files |
| Rate limit error | Wait and retry |

### Frontend Issues

| Issue | Solution |
|-------|----------|
| CORS error | Check `CORS_ORIGINS` env var |
| Can't connect to API | Ensure backend is running on port 8000 |
| Slow loading | Check embedding model is cached |

---

## 📄 License

MIT