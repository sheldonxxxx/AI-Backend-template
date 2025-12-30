#!/usr/bin/env python3
"""
FastAPI server for AI Agent Backend Template.

This module provides the main FastAPI application for the AI Agent Backend Template API.
For comprehensive documentation, see: docs/modules/async_api.md

Key Features:
- FastAPI application setup with CORS and middleware
- Router inclusion for all API endpoints
- Database table creation on startup
- Health check endpoint
- Production-ready configuration

Dependencies:
- fastapi>=0.124.4
- uvicorn>=0.38.0
- api/config (configuration management)
- api/routes/* (API route modules)
- utils (logging utilities)
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi import _rate_limit_exceeded_handler

from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import configuration and dependencies
from .config import ENABLE_RATE_LIMITING
from .dependencies import limiter
from .routes.jobs import router as jobs_router

# Import utilities
import logging
from utils import setup_logging

logger = setup_logging(level=logging.INFO, enable_logfire=False)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info("Starting FastAPI server...")

    # Create database tables
    try:
        from .database import create_tables
        create_tables()
        logger.info("Database tables created/verified successfully")
    except Exception as e:
        logger.error(f"Failed to create database tables: {e}")
        # Don't fail startup if database is not available

    yield

    # Shutdown
    logger.info("Shutting down FastAPI server...")


# Create FastAPI app
app = FastAPI(
    title="AgentBase",
    description="AI Agent Backend Template",
    version="1.0.0",
    lifespan=lifespan
)

# Add middleware (conditional rate limiting)
if ENABLE_RATE_LIMITING and limiter:
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
    app.add_middleware(SlowAPIMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(jobs_router)

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)