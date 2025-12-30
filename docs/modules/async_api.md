# Async API Implementation

## Overview

The AI Agent Backend Template API implements asynchronous job processing to handle time-consuming AI operations without blocking API responses. This module uses Celery with Redis for distributed task queuing, gevent for high-concurrency I/O-bound task processing, and PostgreSQL for job tracking.

## Architecture

### Core Components

#### Celery Application (`api/celery_app.py`)
- Configures Celery with Redis broker and result backend
- Uses gevent pool for high-concurrency I/O-bound task processing
- Implements monkey patching for gevent compatibility
- Sets task timeouts, retry policies, and worker settings
- Provides centralized logging configuration

#### Task Definitions (`api/tasks.py`)
- Wraps all AI processing functions as Celery tasks
- Handles job status updates and result storage
- Implements automatic retry on failures

#### API Routes (`api/routes/`)
- Modified endpoints submit jobs asynchronously
- Return job IDs immediately for status tracking
- Maintain backward-compatible job status/result endpoints

### Processing Flow

```mermaid
graph TD
    A[Client Request] --> B[FastAPI Endpoint]
    B --> C[Create Job Record<br/>Status: pending]
    C --> D[Submit Celery Task]
    D --> E[Return job_id]

    F[Celery Worker] --> G[Pick Task]
    G --> H[Update Status: processing]
    H --> I[Execute AI Processing]
    I --> J{Success?}
    J -->|Yes| K[Save Results<br/>Status: completed]
    J -->|No| L[Retry Task<br/>or Status: failed]

    M[Client Polls] --> N["/jobs/{job_id}/status"]
    N --> O[Return Status]
    O --> P{Completed?}
    P -->|Yes| Q["Fetch Results<br/>/jobs/{job_id}/results"]
    P -->|No| M
```

## API Endpoints

### Job Submission Endpoints

All processing endpoints now submit jobs asynchronously and return job information immediately.

#### POST `/identify-content`
**Request Body:**
```json
{
  "input_data": "Input data for processing",
  "title": "Content title (optional)",
  "metadata": "Additional metadata (optional)"
}
```

**Response:**
```json
{
  "job_id": 123,
  "message": "Content identification job submitted successfully",
}
```

#### POST `/generate-structured-content`
**Request Body:**
```json
{
  "input_transcript": "Timestamped input transcript",
  "content_text": "Content text",
  "metadata": "Metadata information"
}
```

**Response:**
```json
{
  "job_id": 124,
  "message": "Structured content generation job submitted successfully",
}
```

#### POST `/search-context`
**Request Body:**
```json
{
  "query": "Search query",
  "language": "Target language"
}
```

**Response:**
```json
{
  "job_id": 125,
  "message": "Context search job submitted successfully",
}
```

#### POST `/analyze-content`
**Request Body:**
```json
{
  "content": "Content to analyze",
  "target_language": "Target language",
  "context": {} // Optional context data
}
```

**Response:**
```json
{
  "job_id": 126,
  "message": "Content analysis job submitted successfully",
}
```

#### POST `/translate-content`
**Request Body:**
```json
{
  "content": "Content to translate",
  "target_language": "Target language",
  "metadata": "Additional metadata (optional)",
  "context": "Previous analysis (optional)"
}
```

**Response:**
```json
{
  "job_id": 127,
  "message": "Content translation job submitted successfully",
}
```

#### POST `/verify-content`
**Request Body:**
```json
{
  "content": "Content to verify",
  "reference_data": "Reference data for comparison",
  "metadata": "Additional metadata (optional)"
}
```

**Response:**
```json
{
  "job_id": 128,
  "message": "Content verification job submitted successfully",
}
```

#### POST `/generate-output`
**Request Body:**
```json
{
  "content_id": 123,
  "target_language": "Target language"
}
```

**Response:**
```json
{
  "job_id": 129,
  "message": "Output generation job submitted successfully",
}
```

### Job Status Endpoints

#### GET `/jobs/{job_id}/status`
Returns current job status information.

**Response:**
```json
{
  "job_id": 123,
  "content_id": 456,
  "job_type": "identify",
  "status": "completed",
  "started_at": "2024-01-01T10:00:00Z",
  "completed_at": "2024-01-01T10:02:30Z",
  "error_message": null,
  "created_at": "2024-01-01T09:59:50Z"
}
```

**Status Values:**
- `pending`: Job submitted, waiting for worker
- `processing`: Job is being processed
- `completed`: Job finished successfully
- `failed`: Job failed (check error_message)

#### GET `/jobs/{job_id}/results`
Returns processing results for a completed job.

**Response:**
```json
[
  {
    "id": 789,
    "job_id": 123,
    "content_type": "json",
    "content": "{\"content_title\": \"Example Content\", \"metadata\": \"Example Metadata\"}",
    "metadata": null,
    "created_at": "2024-01-01T10:02:30Z"
  },
  {
    "id": 790,
    "job_id": 123,
    "content_type": "txt",
    "content": "[00:00.00] Example content",
    "metadata": null,
    "created_at": "2024-01-01T10:02:30Z"
  }
]
```

#### GET `/content/{content_id}/jobs`
Returns all jobs for a specific content item.

## Configuration

### Environment Variables

```bash
# Redis Configuration
REDIS_URL=redis://localhost:6379/0

# Celery Configuration
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```

### Celery Settings

- **Task Timeouts**: 30 minutes hard limit, 25 minutes soft limit
- **Retries**: Up to 3 attempts with 60-second delay
- **Worker Pool**: Gevent pool for I/O-bound tasks (api_queue), prefork for CPU-bound tasks (local_queue)
- **Worker Concurrency**: 100 concurrent green threads for api_queue, 1 process for local_queue
- **Prefetch**: 1 task at a time for reliability
- **Queues**: `api_queue` for external API tasks (gevent), `local_queue` for local model tasks (prefork)

## Deployment

### Docker Compose Setup

```yaml
services:
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]

  celery_api_worker:
    build: .
    command: celery -A api.celery_app worker -Q api_queue --pool=gevent --concurrency=100 --loglevel=info
    depends_on:
      redis:
        condition: service_healthy
      postgres:
        condition: service_healthy

  celery_local_worker:
    build: .
    command: celery -A api.celery_app worker -Q local_queue --loglevel=info --concurrency=1
    depends_on:
      redis:
        condition: service_healthy
      postgres:
        condition: service_healthy

  flower:
    build: .
    command: celery -A api.celery_app flower
    ports:
      - "5555:5555"
    depends_on:
      redis:
        condition: service_healthy
```

### Local Development

Start Redis:
```bash
docker run -p 6379:6379 redis:8-alpine
```

Start Celery workers:
```bash
# API tasks worker (external APIs - I/O bound, uses gevent)
uv run celery -A api.celery_app worker -Q api_queue --pool=gevent --concurrency=100 --loglevel=info

# Local model tasks worker (CPU bound, uses prefork - if needed)
uv run celery -A api.celery_app worker -Q local_queue --pool=prefork --loglevel=info --concurrency=1
```

Start Flower monitoring dashboard:
```bash
uv run celery -A api.celery_app flower
```

Start API server:
```bash
uv run uvicorn api.main:app --reload
```

## Error Handling

### Task Failures
- Automatic retry on transient failures
- Exponential backoff with jitter
- Detailed error logging
- Job status updated to "failed" with error message

### Timeout Handling
- Soft timeout: Graceful shutdown signal
- Hard timeout: Force termination
- Prevents hanging tasks from consuming resources

### Monitoring
- Celery events for task lifecycle tracking
- Worker health monitoring
- Job status persistence in PostgreSQL
- **Flower Dashboard**: Web-based monitoring interface available at `http://localhost:5555`

## Scaling

### Horizontal Scaling
- Multiple Celery workers can be started
- Redis distributes tasks automatically
- No shared state between workers

### Vertical Scaling
- Increase worker concurrency for CPU-intensive tasks
- Add more workers for higher throughput
- Monitor Redis memory usage

## Troubleshooting

### Common Issues

#### Worker Not Starting
```bash
# Check Redis connection
redis-cli ping

# Check Celery configuration
uv run python -c "from api.celery_app import celery_app; print('Celery configured')"
```

#### Jobs Stuck in Pending
- Check if workers are running: `celery -A api.celery_app status`
- Verify Redis connectivity
- Check worker logs for errors

#### High Memory Usage
- Reduce worker concurrency
- Implement task result expiration
- Monitor Redis memory usage

### Logging
- Worker logs include task execution details
- API logs track job submission
- Database logs record status changes

## Migration from Synchronous API

### Backward Compatibility
- Job status and result endpoints remain unchanged
- Existing job tracking database schema preserved
- No breaking changes for status polling clients

### Migration Steps
1. Deploy Redis alongside existing infrastructure
2. Update API with async endpoints
3. Deploy Celery workers
4. Test with subset of traffic
5. Full migration to async processing

## Performance Considerations

### Throughput
- Gevent pool enables 100+ concurrent I/O operations per worker
- Cooperative multitasking maximizes CPU utilization for network-bound tasks
- Redis provides fast task queuing
- PostgreSQL handles result persistence efficiently

### Latency
- Immediate API response for job submission
- Client polling for status updates
- Suitable for long-running AI tasks

### Reliability
- Task retry on failures
- Result persistence in database
- Worker health monitoring

## Future Enhancements

### Priority Queues
- High/low priority task routing
- Premium user fast-track processing

### Monitoring Dashboard
- **Celery Flower**: Web-based monitoring interface for real-time task and worker monitoring
- Real-time metrics and alerts
- Job queue visualization

### Advanced Retry Policies
- Custom retry strategies per task type
- Circuit breaker patterns
- Dead letter queues for failed tasks