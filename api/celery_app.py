"""
Celery application configuration for async task processing.

This module configures Celery for distributed task processing in the AI Agent Backend Template.
For comprehensive documentation, see: docs/modules/async_api.md

Key Features:
- Redis message broker and result backend setup
- Gevent pool configuration for I/O-bound tasks
- Comprehensive timeout and retry settings
- Task serialization and monitoring configuration

Dependencies:
- celery[redis]>=5.3.0
- redis>=7.0.0
- utils/logging_config (pipeline logging)
"""

# Monkey patch for gevent compatibility (must be done at the very beginning)
# from gevent import monkey
# monkey.patch_all(thread=False, select=False)

import os
from celery import Celery
from utils.logging_config import get_logger

import dotenv
dotenv.load_dotenv(".env")

# Get logger for this module
logger = get_logger(__name__)

# Celery configuration
celery_app = Celery(
    'ai_agent_backend_template',
    broker=os.getenv('CELERY_BROKER_URL', 'redis://localhost:6379/0'),
    backend=os.getenv('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0'),
    include=['api.tasks']  # Include task modules
)

# Celery configuration settings
celery_app.conf.update(
    # Task settings
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,

    # Worker settings - Gevent pool for I/O-bound tasks
    worker_concurrency=10,  # Higher concurrency for I/O tasks
    worker_prefetch_multiplier=1,  # Process one task at a time
    task_acks_late=True,  # Acknowledge tasks after completion
    worker_max_tasks_per_child=1000,  # Restart worker after more tasks (gevent is more stable)
    worker_pool_restarts=True,  # Restart pool on failures

    # Timeout settings (30 minutes for AI tasks)
    task_time_limit=1800,  # Hard limit
    task_soft_time_limit=1500,  # Soft limit
    
    task_ignore_result=True,

    # Result backend settings
    result_expires=3600,  # Results expire after 1 hour
    result_cache_max=10000,  # Max cached results

    # Retry settings
    task_default_retry_delay=60,  # Retry delay in seconds
    task_max_retries=3,  # Maximum retry attempts
    
    # Broker connection settings
    broker_connection_retry_on_startup=True,
    
    # Logging
    worker_log_format='[%(asctime)s: %(levelname)s/%(processName)s] %(message)s',
    worker_task_log_format='[%(asctime)s: %(levelname)s/%(processName)s][%(task_name)s(%(task_id)s)] %(message)s',
)


# Optional: Configure Celery events for monitoring
celery_app.conf.task_send_sent_event = True
celery_app.conf.worker_send_task_events = True
celery_app.conf.task_ignore_result = True

logger.info("Celery application configured successfully")