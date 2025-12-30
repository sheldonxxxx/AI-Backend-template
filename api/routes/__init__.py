"""
API routes package for the AI Agent Backend Template.

This package contains FastAPI router modules that define all REST API endpoints.
For comprehensive documentation, see: docs/modules/async_api.md

Modules:
- jobs: Job status and result management endpoints
- content: Content processing and generation endpoints
- content: Content CRUD and management endpoints
- workflows: Workflow orchestration endpoints

Dependencies:
- fastapi>=0.124.4
- api/dependencies (authentication and rate limiting)
- api/database (data access functions)
- api/models (request/response models)
"""