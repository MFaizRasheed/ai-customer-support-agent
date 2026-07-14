import os
import time
import uuid
from datetime import datetime, timezone
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI

from app.prompts import SUPPORT_SYSTEM_PROMPT
from app.memory import get_history
from app.memory import save_message
from app.escalation import should_escalate
from app.tickets import create_ticket
from app.rag import search_documents
from app.websearch import search_web, format_search_results
from app.guards import check_input, check_output, get_safe_response, sanitize_input, sanitize_output
from app.logging import logger

load_dotenv()

client = OpenAI(base_url=os.getenv("OLLAMA_BASE_URL"), api_key="ollama")

MODEL_NAME = os.getenv("MODEL_NAME")

# Keywords that trigger web search
WEB_SEARCH_TRIGGER_WORDS = [
    "latest",
    "current",
    "new",
    "recent",
    "2024",
    "2025",
    "2026",
    "today",
    "news",
    "what is the",
    "how does",
    "tell me about",
]


def should_use_web_search(message: str) -> bool:
    """Check if the message requires web search."""
    message_lower = message.lower()
    return any(word in message_lower for word in WEB_SEARCH_TRIGGER_WORDS)


def ask_agent(session_id: str, message: str) -> dict[str, Any]:
    """
    Process a chat message and return response with metadata.

    Returns:
        dict with: response, session_id, message_id, timestamp, sources, escalated, processing_time_ms
    """
    start_time = time.time()
    message_id = str(uuid.uuid4())
    timestamp = datetime.now(timezone.utc).isoformat()
    sources = []
    escalated = False

    try:
        # -------------------------
        # Input Guard
        # -------------------------
        # Sanitize input first
        message = sanitize_input(message)

        # Check input for inappropriate content
        input_check = check_input(message)
        if not input_check.allowed:
            logger.warning(f"Input blocked for session {session_id}: {input_check.category}")
            return {
                "response": get_safe_response(input_check.category),
                "session_id": session_id,
                "message_id": message_id,
                "timestamp": timestamp,
                "sources": [],
                "escalated": False,
                "processing_time_ms": int((time.time() - start_time) * 1000)
            }

        # -------------------------
        # Escalation Detection
        # -------------------------
        if should_escalate(message):
            ticket = create_ticket(session_id=session_id, issue=message)
            escalated = True

            escalation_response = (
                f"I understand your concern.\n\n"
                f"Your issue has been escalated to a human support agent.\n\n"
                f"Ticket ID: {ticket['ticket_id']}\n"
                f"Status: {ticket['status']}"
            )

            save_message(session_id, "user", message)
            save_message(session_id, "assistant", escalation_response)

            return {
                "response": escalation_response,
                "session_id": session_id,
                "message_id": message_id,
                "timestamp": timestamp,
                "sources": [],
                "escalated": True,
                "processing_time_ms": int((time.time() - start_time) * 1000)
            }

        # -------------------------
        # Retrieve Knowledge Base
        # -------------------------
        retrieved_docs = search_documents(message)

        # Collect sources from RAG
        sources = list(set([doc["source"] for doc in retrieved_docs]))

        context = "\n\n".join([doc["content"] for doc in retrieved_docs])

        # -------------------------
        # Web Search (if needed)
        # -------------------------
        web_results = []
        if should_use_web_search(message):
            web_results = search_web(message, max_results=3)
            if web_results:
                context += "\n\n" + format_search_results(web_results)
                sources.append("web_search")

        # -------------------------
        # Conversation History
        # -------------------------
        history = get_history(session_id)

        messages = [
            {"role": "system", "content": SUPPORT_SYSTEM_PROMPT},
            {
                "role": "system",
                "content": f"""
Company Knowledge Base:

{context}

Use the knowledge base and web search results when answering.
If the answer is not found, say you don't know.
Cite your sources when using web search results.
""",
            },
        ]

        messages.extend(history)

        messages.append({"role": "user", "content": message})

        # -------------------------
        # LLM Call
        # -------------------------
        response = client.chat.completions.create(
            model=MODEL_NAME, temperature=0.3, messages=messages
        )

        answer = response.choices[0].message.content.strip()

        # -------------------------
        # Output Guard
        # -------------------------
        # Sanitize output
        answer = sanitize_output(answer)

        # Check output for harmful content
        output_check = check_output(answer)
        if not output_check.allowed:
            logger.warning(f"Output blocked for session {session_id}: {output_check.category}")
            return {
                "response": get_safe_response("harmful"),
                "session_id": session_id,
                "message_id": message_id,
                "timestamp": timestamp,
                "sources": [],
                "escalated": False,
                "processing_time_ms": int((time.time() - start_time) * 1000)
            }

        # -------------------------
        # Save Conversation
        # -------------------------
        save_message(session_id, "user", message)
        save_message(session_id, "assistant", answer)

        return {
            "response": answer,
            "session_id": session_id,
            "message_id": message_id,
            "timestamp": timestamp,
            "sources": sources,
            "escalated": escalated,
            "processing_time_ms": int((time.time() - start_time) * 1000)
        }

    except Exception as e:
        logger.error(f"Agent error: {e}", exc_info=True)

        return {
            "response": "Sorry, the support system is currently unavailable. Please try again later.",
            "session_id": session_id,
            "message_id": message_id,
            "timestamp": timestamp,
            "sources": [],
            "escalated": False,
            "processing_time_ms": int((time.time() - start_time) * 1000)
        }