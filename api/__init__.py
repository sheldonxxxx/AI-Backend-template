"""
AI Agent Backend Template API package.

This package provides the FastAPI REST API for the AI Agent Backend Template,
exposing all core processing functions as asynchronous endpoints with job management.

For comprehensive documentation, see: docs/modules/async_api.md

Key Features:
- RESTful API endpoints for content processing and job management
- Asynchronous job processing with Celery + Redis
- PostgreSQL database integration with SQLModel
- Authentication and rate limiting
- Comprehensive error handling and logging

Dependencies:
- fastapi>=0.124.4
- sqlmodel>=0.0.27
- celery[redis]>=5.3.0
- psycopg2-binary>=2.9.9
- python-dotenv>=1.1.1
"""