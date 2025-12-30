"""
Celery task definitions for async processing.

This module defines Celery tasks that wrap the core processing functions for asynchronous execution.
For comprehensive documentation, see: docs/modules/async_api.md

Key Features:
- Celery task wrappers for all core processing functions
- Thread-safe model caching for transcription
- Error handling and retry logic for robust processing
- Workflow chaining for complex processing pipelines
- Database integration for job status tracking

Dependencies:
- celery[redis]>=5.3.0
- api/celery_app (Celery configuration)
- api/database (database operations)
- core/* (processing modules)
- utils/logging_config (pipeline logging)
"""

import logging
from utils.logging_config import setup_logging

logger = setup_logging(level=logging.INFO, enable_logfire=True)