# Architecture: AI Agent Backend Template

## System Architecture

Modular backend architecture with independent components that can run standalone or as part of complex AI workflows. Supports various AI tasks including transcription, generation, translation, and content processing.

### Core Components

#### Job Processing (`api/tasks.py`)
- Asynchronous task execution using Celery
- Support for various AI processing tasks
- Result storage and status tracking

#### Workflow Management (`api/routes/workflows.py`)
- Orchestrates complex multi-step AI pipelines
- Supports both individual tasks and chained workflows
- Status monitoring and restart capabilities

#### Content Management (`api/routes/jobs.py`)
- Job submission and monitoring endpoints
- Result versioning and editing capabilities
- Content management system integration

#### Database Layer (`api/database.py`)
- PostgreSQL with SQLModel ORM
- Job and workflow status tracking
- Result storage and versioning

### Data Flow Architecture

#### Job Processing Flow
```
User Request → FastAPI Endpoint → Job Creation → Celery Queue → Worker Processing → Result Storage
```

#### Workflow Processing Flow
```
Workflow Request → Workflow Job → Task Chaining → Individual Jobs → Result Aggregation
```

### Technical Architecture

#### Configuration Management
- Environment variables for API configuration (api_key, base_url, model)
- Support for custom base URLs for OpenAI-compatible services
- Logging configuration through centralized module

#### Logging Architecture (`utils/logging_config.py`)
- Centralized logging configuration across all modules
- Consistent format and level management
- Support for both console and file logging
- UTF-8 encoding for international characters

#### Error Handling
- Comprehensive exception handling in each module
- Graceful degradation when components fail
- Detailed logging of errors and warnings
- Validation of inputs and outputs

### API Integration Architecture

The system uses OpenAI-compatible APIs for various AI tasks:
- Custom base URL support for alternative providers
- Model selection through environment variables
- Structured prompting for consistent outputs
- Error handling for API failures

### Processing Pipeline Architecture

The system supports both component-level and full-workflow processing:
- Individual modules can be run standalone
- Workflow orchestrator coordinates complex pipelines
- Batch processing handles multiple tasks with parallel execution
- Checkpoint-based processing (skips completed steps when possible)
- Parallel processing across workflow steps for improved performance

### Async API Processing Architecture

The REST API implements asynchronous job processing for AI-intensive operations to prevent timeouts:
- **FastAPI Endpoints**: Accept requests and submit jobs to Celery queue, return job_id immediately
- **Celery Workers**: Background processes executing AI tasks
- **Redis Broker**: Message queue for task distribution and result storage
- **PostgreSQL**: Job status tracking and result storage
- **Client Polling**: Status/result endpoints for job monitoring

#### Async Processing Flow

```mermaid
graph TD
    A[User Request] --> B[FastAPI Endpoint]
    B --> C[Create Job Record<br>Status: pending]
    C --> D[Submit to Celery Queue]
    D --> E[Return job_id]

    F[Celery Worker] --> G[Pick Task]
    G --> H[Update Status: processing]
    H --> I[Execute AI Processing]
    I --> J{Success?}
    J -->|Yes| K[Save Results<br>Status: completed]
    J -->|No| L[Status: failed]

    M[User Polls] --> N["/jobs/{job_id}/status"]
    N --> O[Return Status]
    O --> P{Completed?}
    P -->|Yes| Q["Fetch Results<br>/jobs/{job_id}/results"]
    P -->|No| M
```

### Documentation Architecture

The project implements a centralized documentation architecture optimized for AI maintenance:

#### Documentation Structure
```
docs/
├── README.md (main project documentation)
├── modules/ (individual module documentation)
└── guides/ (development and troubleshooting guides)
    └── alembic-usage.md (comprehensive Alembic migration guide)
```

#### Code Documentation Approach
- **Minimal Reference-Style Docstrings**: Clean, focused code files (~50 lines each)
- **Centralized Module Documentation**: Comprehensive markdown files (~400 lines each)
- **Cross-Referenced Architecture**: Documentation links between related modules
- **AI-Optimized Structure**: Efficient for automated maintenance and context window management
- **Chart Format**: Use Mermaid for all charts and diagrams in this project