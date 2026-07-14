import os
from datetime import datetime, timedelta

from app.database import get_connection
from app.logging import logger

# Default cleanup: keep sessions for 30 days
DEFAULT_SESSION_RETENTION_DAYS = int(os.getenv("SESSION_RETENTION_DAYS", "30"))


def get_history(session_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT role, content
        FROM conversations
        WHERE session_id = ?
        ORDER BY id
        """,
        (session_id,),
    )

    rows = cursor.fetchall()

    conn.close()

    return [{"role": row["role"], "content": row["content"]} for row in rows]


def save_message(session_id, role, content):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO conversations
        (
            session_id,
            role,
            content
        )
        VALUES (?, ?, ?)
        """,
        (session_id, role, content),
    )

    conn.commit()
    conn.close()


def cleanup_old_sessions(days: int = DEFAULT_SESSION_RETENTION_DAYS) -> dict:
    """
    Delete conversations older than specified days.

    Args:
        days: Number of days to keep conversations (default from SESSION_RETENTION_DAYS env var)

    Returns:
        Dict with deleted_count
    """
    conn = get_connection()
    cursor = conn.cursor()

    cutoff_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")

    # Delete old conversations
    cursor.execute(
        "DELETE FROM conversations WHERE created_at < ?",
        (cutoff_date,)
    )
    deleted_conversations = cursor.rowcount

    conn.commit()
    conn.close()

    logger.info(f"Cleanup: deleted {deleted_conversations} conversations older than {days} days")

    return {"deleted_conversations": deleted_conversations}


def get_session_count() -> dict:
    """Get count of active sessions and total messages."""
    conn = get_connection()
    cursor = conn.cursor()

    # Count unique sessions
    cursor.execute("SELECT COUNT(DISTINCT session_id) as count FROM conversations")
    session_count = cursor.fetchone()["count"]

    # Count total messages
    cursor.execute("SELECT COUNT(*) as count FROM conversations")
    message_count = cursor.fetchone()["count"]

    conn.close()

    return {
        "active_sessions": session_count,
        "total_messages": message_count
    }
