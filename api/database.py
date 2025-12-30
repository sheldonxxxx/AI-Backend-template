"""
Database models and connection for AI Agent Backend Template API.

This module provides SQLModel database models and connection management for the AI Agent Backend Template.
For comprehensive documentation, see: docs/modules/async_api.md

Key Features:
- SQLModel ORM models for content, jobs, and results
- PostgreSQL connection pooling and session management
- Pydantic validation models for API requests
- Comprehensive error handling
- Database migration support with Alembic

Dependencies:
- sqlmodel>=0.0.27
- psycopg2-binary>=2.9.9
- pydantic>=2.0.0
- utils/logging_config (pipeline logging)
"""

from utils.logging_config import get_logger

logger = get_logger(__name__)
