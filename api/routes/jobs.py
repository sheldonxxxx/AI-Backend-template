"""
Routes for job status and result queries.

This module provides FastAPI endpoints for managing processing jobs and their results.
For comprehensive documentation, see: docs/modules/async_api.md

Key Features:
- Job status retrieval and monitoring
- Processing result management with versioning
- Result editing and revision capabilities
- Job listing and deletion operations

Dependencies:
- fastapi>=0.124.4
- api/database (job and result operations)
- api/models (response models)
- api/dependencies (authentication)
"""

from fastapi import APIRouter, Depends

from ..dependencies import verify_api_key

router = APIRouter()
