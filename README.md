# AI Customer Support Agent

A full-stack AI-powered customer support chatbot with RAG, web search, and real-time capabilities.

![Python](https://img.shields.io/badge/python-3.11+-blue)
![React](https://img.shields.io/badge/react-19-blue)
![FastAPI](https://img.shields.io/badge/fastapi-green)
![License](https://img.shields.io/badge/license-MIT-yellow)

---

## Features

### Backend
- 🤖 **AI Chat** - Local LLM via Ollama
- 📚 **RAG Knowledge Base** - TXT and PDF support with FAISS
- 🔍 **Web Search** - DuckDuckGo integration for current info
- 🛡️ **Content Safety** - Input/output guards for inappropriate content
- ⚡ **Rate Limiting** - Protection against abuse
- 📊 **Logging** - Structured logging with file rotation
- 🧹 **Auto-cleanup** - Session and ticket management
- 🔌 **WebSocket** - Real-time chat support
- ✅ **Health Checks** - API health and readiness endpoints

### Frontend
- 💬 **Real-time Chat** - Smooth message interface
- 📊 **API Status** - Live connection indicator
- 🎫 **Ticket Management** - View and update support tickets
- 🎨 **Design System** - Dark theme with gold accents
- 📱 **Responsive** - Works on desktop and mobile

---

## Quick Start

### Prerequisites

- Node.js 18+
- Python 3.11+
- Ollama installed

### 1. Start Backend

```bash
# Start Ollama (separate terminal)
ollama serve

# Start backend
uvicorn app.main:app --reload
```

API runs at **http://localhost:8000**

### 2. Start Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at **http://localhost:3000**

---

## Architecture

```
ai-customer-support-agent/
├── app/                    # Backend (Python/FastAPI)
│   ├── agent.py           # Core AI agent
│   ├── rag.py             # RAG with FAISS
│   ├── websearch.py       # DuckDuckGo search
│   ├── guards.py          # Content safety
│   └── ...
├── data/docs/             # Knowledge base
├── frontend/              # Frontend (React/Vite)
│   └── src/
│       ├── components/    # UI components
│       └── lib/api.ts     # API client
└── LAUNCH.md             # Full launch guide
```

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OLLAMA_BASE_URL` | `http://localhost:11434/v1` | Ollama endpoint |
| `MODEL_NAME` | `minimax-m2.5:cloud` | LLM model |
| `CHAT_RATE_LIMIT` | `30/minute` | Rate limit |

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check |
| `POST` | `/chat` | Send message |
| `GET` | `/chat/{id}` | Get history |
| `GET` | `/tickets` | List tickets |
| `WS` | `/ws/chat` | WebSocket chat |

---

## Documentation

- [LAUNCH.md](LAUNCH.md) - Detailed launch guide
- [CLAUDE.md](CLAUDE.md) - Developer guidance
- [DESIGN.md](DESIGN.md) - Design system

---

## Tech Stack

### Backend
- FastAPI
- SQLite
- FAISS
- Ollama
- DuckDuckGo

### Frontend
- React 19
- TypeScript
- Vite
- Tailwind CSS

---

## License

MIT