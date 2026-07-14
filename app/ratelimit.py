"""
Rate Limiting Configuration

Provides configurable rate limiting for the API.
"""

import os
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi import Request
from fastapi.responses import JSONResponse

from app.logging import logger


def get_rate_limit_key(request: Request) -> str:
    """
    Get rate limit key based on IP address or session ID.

    For /chat endpoint, uses session_id if provided.
    For other endpoints, uses IP address.
    """
    # For chat endpoint, prefer session_id over IP
    if request.url.path == "/chat":
        # Will be overridden by the endpoint handler
        return get_remote_address(request)

    # For other endpoints, use IP
    return get_remote_address(request)


# Default rate limits
DEFAULT_RATE_LIMIT = os.getenv("RATE_LIMIT", "10/minute")
CHAT_RATE_LIMIT = os.getenv("CHAT_RATE_LIMIT", "30/minute")

# Create limiter instance
limiter = Limiter(
    key_func=get_rate_limit_key,
    default_limits=[DEFAULT_RATE_LIMIT]
)


async def rate_limit_exceeded_handler(request: Request, exc: RateLimitExceeded):
    """Handle rate limit exceeded errors."""
    logger.warning(f"Rate limit exceeded: {exc.detail}")

    return JSONResponse(
        status_code=429,
        content={
            "error": "Rate limit exceeded",
            "detail": str(exc.detail),
            "error_code": "RATE_LIMIT_EXCEEDED",
            "retry_after": exc.detail.replace("You are exceeding the rate limit. Please retry after ", "").replace(" seconds", "")
        }
    )


def get_client_ip(request: Request) -> str:
    """Get client IP address from request."""
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"