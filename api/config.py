"""
Configuration management for the AI Agent Backend Template API.

This module handles environment variable configuration for the AI Agent Backend Template API.
For comprehensive documentation, see: docs/modules/async_api.md

Key Features:
- Database connection configuration (PostgreSQL)
- API authentication and rate limiting settings
- Environment variable validation and defaults
- Rate limit configuration per endpoint type

Dependencies:
- python-dotenv>=1.1.1
"""

import os
from typing import Dict

DEFAULT_RATE_LIMIT = "10/minute"

# Database Configuration (all required - no defaults)
DATABASE_HOST = os.getenv("DATABASE_HOST")
DATABASE_PORT = os.getenv("DATABASE_PORT")
DATABASE_NAME = os.getenv("DATABASE_NAME")
DATABASE_USER = os.getenv("DATABASE_USER")
DATABASE_PASSWORD = os.getenv("DATABASE_PASSWORD")

# Construct database URL from components
DATABASE_URL = f"postgresql+psycopg2://{DATABASE_USER}:{DATABASE_PASSWORD}@{DATABASE_HOST}:{DATABASE_PORT}/{DATABASE_NAME}"

# API Configuration
API_KEY = os.getenv("API_KEY")

# Rate limiting configuration
ENABLE_RATE_LIMITING = os.getenv("ENABLE_RATE_LIMITING", "true").lower() == "true"
RATE_LIMITS: Dict[str, str] = {
    'extract_metadata': os.getenv('RATE_LIMIT_EXTRACT_METADATA', DEFAULT_RATE_LIMIT),
    'identify_content': os.getenv('RATE_LIMIT_IDENTIFY_CONTENT', DEFAULT_RATE_LIMIT),
    'generate_structured_content': os.getenv('RATE_LIMIT_GENERATE_STRUCTURED_CONTENT', DEFAULT_RATE_LIMIT),
    'search_context': os.getenv('RATE_LIMIT_SEARCH_CONTEXT', DEFAULT_RATE_LIMIT),
    'analyze_content': os.getenv('RATE_LIMIT_ANALYZE_CONTENT', DEFAULT_RATE_LIMIT),
    'translate_content': os.getenv('RATE_LIMIT_TRANSLATE_CONTENT', DEFAULT_RATE_LIMIT),
    'verify_content': os.getenv('RATE_LIMIT_VERIFY_CONTENT', DEFAULT_RATE_LIMIT),
    'transcribe': os.getenv('RATE_LIMIT_TRANSCRIBE', DEFAULT_RATE_LIMIT),
    'generate_output': os.getenv('RATE_LIMIT_GENERATE_OUTPUT', DEFAULT_RATE_LIMIT),
}
