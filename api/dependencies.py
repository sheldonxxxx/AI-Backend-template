"""
Dependencies for the AI Agent Backend Template API.

This module provides FastAPI dependency injection functions for the AI Agent Backend Template API.
For comprehensive documentation, see: docs/modules/async_api.md

Key Features:
- API key authentication dependency
- Conditional rate limiting based on configuration
- Request validation and error handling

Dependencies:
- fastapi>=0.124.4
- slowapi>=0.1.9
- api/config (configuration management)
"""

from fastapi import Request, HTTPException
from slowapi import Limiter

from .config import API_KEY, ENABLE_RATE_LIMITING
from slowapi.util import get_remote_address

# Initialize limiter conditionally
limiter = None
if ENABLE_RATE_LIMITING:
    limiter = Limiter(key_func=get_remote_address)


def verify_api_key(request: Request):
    """
    Verify API key from header (optional if not configured).

    Checks for X-API-Key header in the request. If API_KEY is configured,
    validates that the provided key matches. If not configured, allows all requests.

    Args:
        request (Request): FastAPI request object

    Returns:
        str or None: API key if valid, None if not configured

    Raises:
        HTTPException: If API key is required but invalid or missing
    """
    if not API_KEY:
        # API key not configured, skip authentication
        return None

    api_key = request.headers.get("X-API-Key")
    if api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return api_key


def conditional_limit(limit_str: str):
    """
    Apply rate limit only if rate limiting is enabled.

    Returns a decorator that applies rate limiting conditionally based on
    ENABLE_RATE_LIMITING configuration. If disabled, returns the original function.

    Args:
        limit_str (str): Rate limit string (e.g., "10/minute")

    Returns:
        callable: Decorator function that applies rate limiting if enabled
    """
    def decorator(func):
        if ENABLE_RATE_LIMITING and limiter:
            return limiter.limit(limit_str)(func)
        return func
    return decorator