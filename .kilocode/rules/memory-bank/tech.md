# Technology: AI Agent Backend Template

## Core Technologies

### Python 3.13+
Modern Python version providing latest language features and performance improvements.

### Audio Processing Libraries
- **faster-whisper**: ASR transcription with word-level timestamps (CPU-compatible)

### Metadata Extraction
- **mutagen**: Audio metadata extraction with multiple format support

### API Integration
- **FastAPI**: Modern REST API framework with automatic OpenAPI documentation
- **SQLModel**: SQLAlchemy + Pydantic integration for database models with production-ready features (connection pooling, session factory, error handling, migrations)
- **Pydantic AI**: Structured LLM interactions for LRC generation and translation
- **python-dotenv**: Environment variable management
- **Alembic**: Database migration tool for schema versioning
- **Celery**: Distributed task queue for asynchronous job processing
- **Redis**: Message broker and result backend for Celery

### Package Management
- **uv**: Modern Python package manager for dependency management

## Development Tools and Practices

### Running Python Code
- **Always use `uv run` to execute Python scripts** instead of direct `python` or `python3` commands
- This ensures the correct virtual environment and dependencies are used

### Logging Framework
- **logging module**: Built-in Python logging with centralized configuration
- **utils/logging_config.py**: Centralized logging setup across all modules

### File Path Management
- **pathlib**: Modern Python path handling with Path objects
- **utils.py**: Centralized utility functions for file operations

## Technical Constraints

### Processing Constraints
- CPU-based processing for broad compatibility
- Parallel processing across pipeline steps for improved performance
- Large memory requirements for audio processing and models
- Timezone-aware UTC datetime objects used throughout for consistent time handling

### API Constraints
- Requires OpenAI-compatible API key for LRC generation and translation
- Rate limits may apply depending on API provider
- Model-specific token limits may affect processing of long lyrics

### Audio Format Constraints
- Primary focus on FLAC files (though other formats supported)
- Quality loss possible during vocal separation
- Large file sizes during intermediate processing steps

## Dependencies

### Core Dependencies
- audio-separator[cpu]>=0.39.0
- faster-whisper>=1.2.0
- mutagen>=1.47.0
- fastapi>=0.124.4
- sqlmodel>=0.0.27
- psycopg2-binary>=2.9.9
- pydantic-ai>=1.0.15
- python-dotenv>=1.1.1
- requests>=2.32.5
- slowapi>=0.1.9
- uvicorn>=0.38.0
- python-multipart>=0.0.20
- alembic>=1.13.0
- celery[redis]>=5.3.0
- redis>=7.0.0

## Configuration Management

### Environment Variables
- api_key: API key for OpenAI-compatible service
- base_url: Base URL for OpenAI-compatible API
- model: Model name for LRC generation
- DATABASE_HOST: PostgreSQL host
- DATABASE_PORT: PostgreSQL port (default: 5432)
- DATABASE_NAME: Database name
- DATABASE_USER: Database username
- DATABASE_PASSWORD: Database password
- API_KEY: Optional API authentication key
- ENABLE_RATE_LIMITING: Enable rate limiting
- REDIS_URL: Redis connection URL (default: redis://localhost:6379/0)
- CELERY_BROKER_URL: Celery broker URL (uses REDIS_URL)
- CELERY_RESULT_BACKEND: Celery result backend URL (uses REDIS_URL)

### Directory Structure
- input/: Input audio files
- output/: Final LRC files
- tmp/: Temporary intermediate files
- models/: Audio separation models
- api/: FastAPI server with PostgreSQL integration