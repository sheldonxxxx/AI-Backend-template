# AI Agent Backend Template

[![Quality Gate Status](https://sonarcloud.io/api/project_badges/measure?project=sheldonxxxx_AutoLyrics_AI&metric=alert_status)](https://sonarcloud.io/summary/new_code?id=sheldonxxxx_AutoLyrics_AI)

🤖 **Scalable AI Agent Infrastructure** → ⚡ **Asynchronous Task Management** → 🔄 **Workflow Orchestration** → 📊 **AI Content Processing**

Python-based template for building AI agent backends with modular components, asynchronous job queuing, and REST API interfaces. This production-ready template features a well-structured modular architecture supporting both individual AI tasks and complex workflow processing, including comprehensive batch processing with parallel execution for efficient resource management and seamless integration with specialized AI modules for each stage of the agent workflow.

## Table of Contents

- [Project Summary](#-project-summary)
- [Features](#features)
- [Installation](#installation)
- [Usage](#usage)
   - [API Server (Asynchronous Processing)](#api-server-asynchronous-processing)
   - [CLI Pipeline (Batch Processing)](#cli-pipeline-batch-processing)
- [Configuration](#configuration)
- [Pipeline Architecture](#pipeline-architecture)
- [API Guides](#api-guides)
- [Requirements](#requirements)
- [Contributing](#contributing)

## 🚀 Template Overview

| **Input** | **Process** | **Output** |
|-----------|-------------|------------|
| Various data types | AI agent processing → job queuing → workflow orchestration → content generation | Structured AI results (JSON, text, media) |

## Features

- **Job Processing**: Asynchronous task execution with status tracking and result storage
- **Workflow Management**: Configurable workflows for complex multi-step AI pipelines
- **API Integration**: RESTful endpoints for job submission and monitoring
- **Content Generation**: AI-powered text and media generation
- **Translation Services**: Multi-language translation capabilities
- **Batch Processing**: Handle multiple tasks with parallel execution
- **Result Versioning**: Track and manage different versions of outputs
- **Content Management**: APIs for editing, revising, and versioning AI outputs
- **Resume Functionality**: Resume interrupted processing by skipping completed tasks
- **CSV Reporting**: Generate detailed CSV reports of processing results with timestamps
- **Progress Tracking**: Real-time progress bars and logging for monitoring batch processing
- **Parallel Processing**: Support for concurrent task execution across multiple workers
- **Multi-Device Support**: Automatic hardware detection with optimized processing for different architectures
- **Model Management**: Efficient model loading and caching for improved performance
- **Dedicated Queues**: Separate Celery queues for different task types to optimize resource allocation

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd ai-agent-backend-template
```

2. Install dependencies using uv:
```bash
uv sync
```

3. Set up environment variables by creating a `.env` file:
```env
api_key=
base_url=
model=

# MCP Server Configuration for web search (choose one option below)
# Option 1: Remote MCP server (recommended for production)
MCP_SEARXNG_SERVER_URL=http://your-server:3000/mcp

# Option 2: Local MCP server (requires npx installed)
# SEARXNG_URL=http://your-searxng-instance:8080

# Optional: Logfire observability (for advanced logging and monitoring)
LOGFIRE_WRITE_TOKEN=
```

## Usage

### API Server (Asynchronous Processing)

The project includes a FastAPI server with asynchronous job processing for AI-intensive operations:

#### Quick Start with Docker
```bash
# Start all services (API, PostgreSQL, Redis, Celery workers)
cd api && docker-compose up --build

# The setup includes:
# - API server on port 8000
# - PostgreSQL database
# - Redis message broker
# - General Celery worker (api_queue)
# - Dedicated transcription worker (transcription_queue) with model preloading
# - Flower monitoring on port 5555
```

#### Manual Setup
```bash
# Start Redis
docker run -p 6379:6379 redis:7-alpine

# Start Celery workers (can run multiple with different configurations)
uv run celery -A api.celery_app worker --loglevel=info -Q api_queue,transcription_queue

# Or run dedicated workers for specific queues:
# General tasks worker
cd api && uv run celery -A api.celery_app worker --loglevel=info -Q api_queue

# Dedicated transcription worker (with model preloading)
cd api && TRANSCRIBE_DEVICE=mps uv run celery -A api.celery_app worker --loglevel=info -Q transcription_queue

# Start API server
uv run uvicorn api.main:app --host 0.0.0.0 --port 8000
```

#### API Usage

##### Individual Processing Endpoints
```bash
# Submit a song identification job
curl -X POST "http://localhost:8000/identify-song" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-api-key" \
  -d '{"transcript": "your ASR transcript here"}'

# Check job status
curl "http://localhost:8000/jobs/123/status"

# Get results when complete
curl "http://localhost:8000/jobs/123/results"
```

##### Workflow Endpoints (Recommended)

For complete end-to-end AI processing with step-by-step tracking:

```bash
# Start a full workflow with transcript input
curl -X POST "http://localhost:8000/workflows/transcript" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-api-key" \
  -d '{
    "transcript": "your ASR transcript text here",
    "target_language": "zh-TW",
    "artist": "optional artist hint",
    "title": "optional title hint"
  }'

# Response: {"workflow_id": 123, "message": "Workflow started"}

# Check workflow progress (shows all steps)
curl "http://localhost:8000/workflows/123/status"

# Response shows workflow and individual step statuses:
# {
#   "workflow_id": 123,
#   "status": "processing",
#   "current_step": "generate_lrc",
#   "steps": [
#     {"step": "identify_song", "job_id": 456, "status": "completed"},
#     {"step": "search_song_story", "job_id": 457, "status": "completed"},
#     {"step": "generate_lrc", "job_id": 458, "status": "processing"},
#     {"step": "explain_lyrics", "job_id": 459, "status": "pending"},
#     {"step": "translate_lrc", "job_id": 460, "status": "pending"}
#   ]
# }

# Restart failed workflow from failed step
curl -X POST "http://localhost:8000/workflows/123/restart"
```

**Workflow Steps:**
1. **identify_content** - Identify and extract content metadata
2. **search_context** - Find background information and context
3. **generate_content** - Generate structured content using AI
4. **process_content** - Process and analyze content
5. **translate_content** - Translate content to target language

For comprehensive API documentation, see: [`docs/modules/async_api.md`](docs/modules/async_api.md)

### CLI Pipeline (Batch Processing)

#### Quick Start

Run the main batch processing script with default settings:
```bash
uv run process_lyrics.py <path to input folder>
```

### Command Line Arguments

The `process_lyrics.py` script supports the following command line arguments:

| Argument | Short | Description | Default |
|----------|-------|-------------|---------|
| `input_dir` | - | Input directory containing data files | `input` |
| `--output-dir` | `-o` | Output directory for final AI results | `output` |
| `--temp-dir` | `-t` | Temporary directory for intermediate files | `tmp` |
| `--resume` | - | Resume processing by skipping files that already have output files | `False` |
| `--log-level` | - | Logging level (DEBUG, INFO, WARNING, ERROR) | `INFO` |
| `--logfire` | - | Enable Logfire integration for advanced logging | `False` |
| `--csv-output` | `-c` | CSV file to save processing results | `results_YYYYMMDDHHMMSS.csv` |
| `--no-color` | - | Disable colored logging output | `False` |
| `--language` | - | Target language for processing | From environment or English |
| `--transcription-model` | - | AI model size to use | `large-v3` |
| `--device` | - | Device to run AI model on (use 'mps' for Apple Silicon with MLX) | `cpu` |
| `--compute-type` | - | Compute type for AI model | `float16` |

#### Example Usage

```bash
# Basic usage with custom directories
uv run process_lyrics.py /path/to/music --output-dir /path/to/output --temp-dir /path/to/temp

# Resume interrupted processing with debug logging
uv run process_lyrics.py input --resume --log-level DEBUG

# Process with custom translation language and CSV output
uv run process_lyrics.py input --language Japanese --csv-output results.csv

# Full featured processing with all options
uv run process_lyrics.py input \
  --output-dir output \
  --temp-dir tmp \
  --resume \
  --log-level INFO \
  --csv-output processing_results.csv \
  --language "Traditional Chinese"
```

## Configuration

### Environment Variables

The following environment variables can be configured in your `.env` file:

| Variable | Required | Description |
|----------|----------|-------------|
| `api_key` | Yes | API key for OpenAI-compatible service (e.g., DashScope) |
| `base_url` | Yes | Base URL for the OpenAI-compatible API endpoint |
| `model` | Yes | Model name for AI content generation and processing |
| `MCP_SEARXNG_SERVER_URL` | No* | Remote MCP server URL for web search (e.g., `http://server:3000/mcp`) |
| `SEARXNG_URL` | No* | SearXNG instance URL for local MCP server (fallback when remote MCP not available) |
| `LOGFIRE_WRITE_TOKEN` | No | Optional token for Logfire observability and advanced logging |

### Worker Configuration (API Server)

For the asynchronous API server, Celery workers can be configured with different hardware settings via environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `TRANSCRIBE_DEVICE` | Device for AI processing (`cpu`, `cuda`, `mps` for Apple Silicon with MLX) | `cpu` |
| `TRANSCRIBE_COMPUTE_TYPE` | Compute type for AI model (`float16`, `int8`, etc.) | `float16` |
| `TRANSCRIBE_MODEL_SIZE` | AI model size (`large-v3`, `medium`, etc.) | `large-v3` |

**Note:** When `TRANSCRIBE_DEVICE=mps`, the system automatically uses MLX-optimized AI processing for Apple Silicon hardware.

#### Worker Examples
```bash
# General worker (handles all tasks)
uv run celery -A api.celery_app worker --loglevel=info -Q api_queue,transcription_queue

# Dedicated AI processing worker with Apple Silicon (automatic MLX + model preloading)
TRANSCRIBE_DEVICE=mps uv run celery -A api.celery_app worker --loglevel=info -Q transcription_queue

# Dedicated AI processing worker with GPU
TRANSCRIBE_DEVICE=cuda uv run celery -A api.celery_app worker --loglevel=info -Q transcription_queue

# General tasks worker (non-AI processing tasks)
uv run celery -A api.celery_app worker --loglevel=info -Q api_queue
```

**Note:** AI processing workers automatically preload the AI model at startup for faster response times. Use dedicated AI processing queues for high-volume AI workloads.

*Note: Either `MCP_SEARXNG_SERVER_URL` or `SEARXNG_URL` is required for content identification functionality.

### Remote MCP Server Setup (Optional)

#### Docker Compose (quickest setup)**
```yaml
services:
  mcp-searxng:
    image: ghcr.io/sheldonxxxx/mcp-searxng:latest
    container_name: mcp-searxng
    environment:
      - SEARXNG_URL=http://searxng:8080
      - MCP_HTTP_PORT=3000
    restart: unless-stopped
    ports:
      - 3000:3000
```

**For detailed setup instructions and configuration, see**: [https://github.com/sheldonxxxx/mcp-searxng.git](https://github.com/sheldonxxxx/mcp-searxng.git)

**List of public Searxng server: [https://searx.space](https://searx.space)**

### Logging

All scripts support configurable logging levels:
```bash
uv run extract_metadata.py input/your_song.flac --log-level DEBUG
```

#### Logfire Integration

For advanced observability and monitoring, you can enable Logfire integration:

1. Set the `LOGFIRE_WRITE_TOKEN` environment variable in your `.env` file
2. Use the `--logfire` flag when running `process_lyrics.py`:
```bash
uv run process_lyrics.py input --logfire
```

Logfire provides enhanced logging capabilities including structured logging, performance monitoring, and detailed error tracking for production deployments.

### Output Directories

- Input files should be placed in the `input/` directory
- Output files are saved in the `output/` directory
- Models are stored in the `models/` directory

## Pipeline Architecture

The system supports both individual task processing and complex workflow orchestration:

### Individual Task Processing
- Modular components that can run standalone
- Support for various AI processing tasks
- Result storage and status tracking

### Workflow Processing
- Orchestrates complex multi-step AI pipelines
- Supports both individual tasks and chained workflows
- Status monitoring and restart capabilities

This modular approach allows for flexible processing, with individual components that can be combined into complex workflows as needed.

### Workflow Details

1. **📥 Input Processing**: Various data types are accepted through REST API endpoints
2. **⚙️ Task Execution**: Individual AI processing tasks run asynchronously via Celery workers
3. **🔗 Workflow Orchestration**: Complex multi-step pipelines coordinate task dependencies
4. **📊 Result Storage**: All processing results stored in PostgreSQL with versioning
5. **🔄 Status Tracking**: Real-time monitoring of job progress and workflow status
6. **🎯 Output**: Structured results returned via API with comprehensive metadata

## API Guides

### Workflow API
For complete end-to-end AI processing with step-by-step progress tracking, use the workflow endpoints. The workflow API orchestrates complex AI pipelines and provides detailed status monitoring.

**Key Features:**
- End-to-end processing with configurable workflows
- Real-time progress tracking across all steps
- Automatic restart from failed steps
- Data flow management between dependent operations

See: [`docs/guides/workflow-api.md`](docs/guides/workflow-api.md)

### Async API Reference
Complete API documentation for all endpoints, including individual processing functions and authentication.

See: [`docs/modules/async_api.md`](docs/modules/async_api.md)

### Database Migration Guide
Instructions for managing database schema changes and migrations.

See: [`docs/guides/alembic-usage.md`](docs/guides/alembic-usage.md)

## Requirements

- Python 3.13+
- [uv](https://github.com/astral-sh/uv) for package management
- API key for OpenAI-compatible service for AI content generation and processing

### Tested Hardware & Models

This project has been tested and verified on:
- **M2 Pro MacBook** (16GB RAM)
- **Mac Mini M4** (16GB RAM)

**Tested LLM Model:**
- **Qwen-plus** (via DashScope API)

### Getting Help

- Check the `tmp/` folder for intermediate processing files to debug issues
- Use `--log-level DEBUG` for detailed logging information
- All processing steps are logged with timestamps for troubleshooting

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request