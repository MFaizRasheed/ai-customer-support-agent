import os
from datetime import datetime, timedelta

from app.database import get_connection
from app.logging import logger

# Default: keep resolved tickets for 90 days
DEFAULT_TICKET_RETENTION_DAYS = int(os.getenv("TICKET_RETENTION_DAYS", "90"))

# Valid ticket statuses
VALID_STATUSES = ["OPEN", "IN_PROGRESS", "RESOLVED", "CLOSED"]


def create_ticket(session_id, issue):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO tickets
        (
            session_id,
            issue
        )
        VALUES (?, ?)
        """,
        (session_id, issue),
    )

    conn.commit()

    ticket_id = cursor.lastrowid

    conn.close()

    logger.info(f"Created ticket {ticket_id} for session {session_id}")
    return {"ticket_id": ticket_id, "status": "OPEN"}


def get_all_tickets():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT *
        FROM tickets
        ORDER BY id DESC
        """
    )

    rows = cursor.fetchall()

    conn.close()

    return [dict(row) for row in rows]


def cleanup_old_tickets(days: int = DEFAULT_TICKET_RETENTION_DAYS) -> dict:
    """
    Delete resolved tickets older than specified days.

    Args:
        days: Number of days to keep resolved tickets (default from TICKET_RETENTION_DAYS env var)

    Returns:
        Dict with deleted_count
    """
    conn = get_connection()
    cursor = conn.cursor()

    cutoff_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")

    # Delete resolved tickets older than cutoff date
    cursor.execute(
        "DELETE FROM tickets WHERE status != 'OPEN' AND created_at < ?",
        (cutoff_date,)
    )
    deleted_tickets = cursor.rowcount

    conn.commit()
    conn.close()

    logger.info(f"Cleanup: deleted {deleted_tickets} resolved tickets older than {days} days")

    return {"deleted_tickets": deleted_tickets}


def get_ticket_by_id(ticket_id: int):
    """Get a single ticket by ID."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,))
    row = cursor.fetchone()

    conn.close()

    return dict(row) if row else None


def update_ticket_status(ticket_id: int, status: str) -> dict:
    """
    Update ticket status.

    Args:
        ticket_id: The ticket ID to update
        status: New status (OPEN, IN_PROGRESS, RESOLVED, CLOSED)

    Returns:
        Updated ticket dict
    """
    if status not in VALID_STATUSES:
        raise ValueError(f"Invalid status. Must be one of: {VALID_STATUSES}")

    conn = get_connection()
    cursor = conn.cursor()

    # Check if ticket exists
    cursor.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,))
    row = cursor.fetchone()

    if not row:
        conn.close()
        return None

    # Update status
    cursor.execute(
        "UPDATE tickets SET status = ? WHERE id = ?",
        (status, ticket_id)
    )
    conn.commit()

    # Get updated ticket
    cursor.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,))
    updated = cursor.fetchone()

    conn.close()

    logger.info(f"Updated ticket {ticket_id} status to {status}")
    return dict(updated)
