import os
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
from fastapi import Response
from fastapi import Request as FastAPIRequest
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, field_validator
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
import uuid

from app.agent import ask_agent
from app.database import init_db
from app.tickets import get_all_tickets, cleanup_old_tickets
from app.memory import cleanup_old_sessions, get_session_count
from app.rag import build_index, index
from app.ratelimit import limiter, CHAT_RATE_LIMIT, rate_limit_exceeded_handler
from app.logging import logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    logger.info("Starting application...")
    try:
        init_db()
        logger.info("Database initialized")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        raise

    try:
        build_index()
        logger.info("RAG index built")
    except Exception as e:
        logger.error(f"RAG index build failed: {e}")
        # Continue without index - not critical

    logger.info("Application ready")
    yield

    logger.info("Shutting down application...")


app = FastAPI(
    title="AI Customer Support Agent",
    description="AI-powered customer support with RAG and web search",
    version="1.0.0",
    lifespan=lifespan
)

# CORS Configuration
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add rate limiter to app state
app.state.limiter = limiter

# Add rate limit exception handler
app.add_exception_handler(RateLimitExceeded, rate_limit_exceeded_handler)


class ChatRequest(BaseModel):
    session_id: str = ""
    message: str

    @field_validator("session_id")
    @classmethod
    def validate_session_id(cls, v):
        if not v:
            return str(uuid.uuid4())
        if len(v) > 100:
            raise ValueError("session_id must be less than 100 characters")
        return v

    @field_validator("message")
    @classmethod
    def validate_message(cls, v):
        if not v or not v.strip():
            raise ValueError("message cannot be empty")
        if len(v) > 5000:
            raise ValueError("message must be less than 5000 characters")
        return v.strip()


class ErrorResponse(BaseModel):
    error: str
    detail: str | None = None
    error_code: str


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    logger.warning(f"HTTP error: {exc.status_code} - {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error="HTTP error",
            detail=exc.detail,
            error_code=f"HTTP_{exc.status_code}"
        ).model_dump()
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="Internal server error",
            detail="An unexpected error occurred",
            error_code="INTERNAL_ERROR"
        ).model_dump()
    )


# Health check endpoints
@app.get("/health")
async def health():
    """Basic health check - is the service running?"""
    return {"status": "ok", "service": "support-agent"}


@app.get("/ready")
async def ready():
    """Readiness check - is the service ready to handle requests?"""
    checks = {
        "database": True,
        "rag_index": index is not None
    }

    all_ready = all(checks.values())

    return {
        "status": "ready" if all_ready else "not_ready",
        "checks": checks
    }


@app.post("/chat")
@limiter.limit(CHAT_RATE_LIMIT)
async def chat(request: FastAPIRequest, request_body: ChatRequest):
    """Handle chat requests with rate limiting."""
    logger.info(f"Chat request from session: {request_body.session_id}")

    # ask_agent returns a dict with metadata
    result = ask_agent(request_body.session_id, request_body.message)

    return result


@app.websocket("/ws/chat")
async def websocket_chat(websocket: WebSocket):
    """
    WebSocket endpoint for real-time chat.

    Client sends: {"session_id": "xxx", "message": "xxx"}
    Server sends: {"type": "message|metadata|error", "data": {...}}
    """
    await websocket.accept()

    try:
        while True:
            # Receive message from client
            data = await websocket.receive_json()

            session_id = data.get("session_id", str(uuid.uuid4()))
            message = data.get("message", "")

            if not message:
                await websocket.send_json({
                    "type": "error",
                    "data": {"message": "Message cannot be empty"}
                })
                continue

            logger.info(f"WebSocket chat request from session: {session_id}")

            # Send metadata first
            await websocket.send_json({
                "type": "metadata",
                "data": {
                    "session_id": session_id,
                    "status": "processing"
                }
            })

            # Process the message
            result = ask_agent(session_id, message)

            # Send the response
            await websocket.send_json({
                "type": "message",
                "data": result
            })

    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        try:
            await websocket.send_json({
                "type": "error",
                "data": {"message": "An error occurred"}
            })
        except:
            pass


@app.get("/chat/{session_id}")
async def get_chat_history(session_id: str, limit: int = 50, offset: int = 0):
    """
    Get chat history for a session.

    Args:
        session_id: The session ID to fetch history for
        limit: Maximum number of messages to return (default 50)
        offset: Number of messages to skip (default 0)
    """
    from app.memory import get_history

    history = get_history(session_id)

    # Apply pagination
    paginated = history[offset : offset + limit]

    return {
        "session_id": session_id,
        "messages": paginated,
        "total": len(history),
        "limit": limit,
        "offset": offset
    }


@app.delete("/chat/{session_id}")
async def delete_chat_session(session_id: str):
    """Delete all messages for a session."""
    from app.memory import get_history

    # First get the count
    history = get_history(session_id)
    count = len(history)

    if count == 0:
        raise HTTPException(status_code=404, detail="Session not found")

    # Delete the messages
    from app.database import get_connection
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM conversations WHERE session_id = ?", (session_id,))
    conn.commit()
    conn.close()

    logger.info(f"Deleted {count} messages for session {session_id}")

    return {
        "status": "deleted",
        "session_id": session_id,
        "messages_deleted": count
    }


@app.get("/tickets")
async def tickets():
    """Get all support tickets."""
    return get_all_tickets()


@app.get("/tickets/{ticket_id}")
async def get_ticket(ticket_id: int):
    """Get a single ticket by ID."""
    from app.tickets import get_ticket_by_id

    ticket = get_ticket_by_id(ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@app.patch("/tickets/{ticket_id}")
async def update_ticket(ticket_id: int, status: str):
    """
    Update ticket status.

    Args:
        ticket_id: The ticket ID to update
        status: New status (OPEN, IN_PROGRESS, RESOLVED, CLOSED)
    """
    from app.tickets import update_ticket_status, VALID_STATUSES

    if status not in VALID_STATUSES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status. Must be one of: {VALID_STATUSES}"
        )

    ticket = update_ticket_status(ticket_id, status)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    return ticket


# Cleanup endpoints (admin only in production)
@app.get("/stats")
async def stats():
    """Get database statistics."""
    session_stats = get_session_count()
    return {
        "sessions": session_stats["active_sessions"],
        "messages": session_stats["total_messages"]
    }


@app.post("/cleanup")
async def cleanup(days_conversations: int = 30, days_tickets: int = 90):
    """
    Manually trigger cleanup of old data.

    Args:
        days_conversations: Delete conversations older than this many days (default 30)
        days_tickets: Delete resolved tickets older than this many days (default 90)
    """
    logger.info(f"Manual cleanup triggered: {days_conversations} days for conversations, {days_tickets} days for tickets")

    conv_result = cleanup_old_sessions(days=days_conversations)
    ticket_result = cleanup_old_tickets(days=days_tickets)

    return {
        "status": "completed",
        "conversations_deleted": conv_result["deleted_conversations"],
        "tickets_deleted": ticket_result["deleted_tickets"]
    }