"""
Pydantic models for the AI Agent Backend Template API.

This module defines Pydantic request/response models for the AI Agent Backend Template API.
For comprehensive documentation, see: docs/modules/async_api.md

Key Features:
- Request validation models for all API endpoints
- Response models for structured API outputs
- Pydantic field validation and serialization
- Type-safe data structures for API communication

Dependencies:
- pydantic>=2.0.0
"""

from typing import Optional, List, TypeVar, Generic
from pydantic import BaseModel, Field

T = TypeVar("T")

class PaginatedResponse(BaseModel, Generic[T]):
    """
    Generic response model for paginated listings.

    Contains paginated data with metadata.
    """

    items: List[T] = Field(description="List of items for the current page")
    total: int = Field(description="Total number of items")
    page: int = Field(description="Current page number")
    limit: int = Field(description="Number of items per page")
    pages: int = Field(description="Total number of pages")
