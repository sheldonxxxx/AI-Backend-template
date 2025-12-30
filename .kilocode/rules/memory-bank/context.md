# Context: AI Agent Backend Template

## Current State

Mature Python-based template for building AI agent backends with modular components, asynchronous job queuing, and REST API interfaces. Well-structured architecture supporting both individual AI tasks and complex workflow processing.

## Active Development Focus

Supporting multiple AI projects with configurable workflows, job processing, and content management. The system handles diverse AI tasks including transcription, generation, translation, and content processing.

## Recent Changes

- **FastAPI REST API Server** (`api/` folder) exposing all core processing functions
- **PostgreSQL Integration** with SQLModel ORM for complete data storage
- **Database-Only Storage Architecture**: PostgreSQL for metadata, jobs, and all content (lyrics, LRC, explanations)
- **Job Status Tracking**: Complete processing progress monitoring with database persistence
- **Job Management Endpoints**: Query job status and retrieve processing results
- **Production-Ready Features**: Authentication, rate limiting, CORS, error handling, Docker deployment
- Centralized documentation architecture
- Refactored batch processing to parallelize across pipeline steps instead of songs for improved performance
- Added song tags to logging for easier Logfire filtering
- **Datetime Handling Fix**: Updated database models to use timezone-aware UTC datetime objects instead of deprecated `datetime.utcnow()`
- **Database Production Readiness**: Added connection pooling, session factory, comprehensive error handling, Alembic migrations, and input validation to `api/database.py`
- **Async API Implementation**: Converted synchronous API endpoints to asynchronous job processing using Celery + Redis for handling time-consuming AI operations
- **Workflow Endpoints**: Added comprehensive workflow management API with POST /workflows (start workflow), GET /workflows/{workflow_id}/status, and POST /workflows/{workflow_id}/restart endpoints
  - **POST /workflows**: Accepts base64-encoded audio file content and optional workflow name, creates workflow job and submits Celery task for full pipeline processing
  - **POST /workflows/transcript**: Accepts ASR transcript text and target language, creates workflow for transcript-based processing using Celery task chaining
  - **GET /workflows/{workflow_id}/status**: Returns workflow status, metadata, and list of associated processing jobs with their individual statuses
  - **POST /workflows/{workflow_id}/restart**: Resets failed workflow and associated jobs to pending status for reprocessing
- **Database Schema Updates**: Added WorkflowJob table and workflow_id foreign key to ProcessingJob table for workflow tracking
  - WorkflowJob table stores workflow metadata (id, name, status, timestamps)
  - ProcessingJob table now links jobs to parent workflows via workflow_id
  - Foreign key relationship enables querying all jobs belonging to a workflow
- **Celery Task Chaining**: Implemented intelligent task chaining for transcript workflows
  - Tasks support both individual execution and chaining by detecting dict inputs (results from previous tasks)
  - Transcript workflow uses Celery chain() to execute: song identification → story search → LRC generation → lyrics explanation → LRC translation
  - Full workflow task runs sequential processing steps: metadata extraction → vocal transcription → song identification → LRC generation → story search → explanation → translation
  - Workflow status automatically updates based on job completion status
- **Blog Post Generation API**: Added POST /generate-post endpoint for generating blog posts from lyrics explanations
  - Accepts song_id and target_language, retrieves latest completed explanation/identification/story data
  - Uses Jinja templates for Traditional Chinese and English post generation
  - Supports filtering explanation data using extra_metadata
  - Saves generated posts as job results in database
  - **Code Refactoring**: Moved utility functions (`validate_url_path`, `extract_reference_links`) to `utils/utils.py`
  - **New Core Module**: Created `core/generate_blog_post.py` for blog post generation logic
  - **SQL Filtering**: Modified `get_latest_completed_result_for_song()` to filter explain results by target_language using PostgreSQL JSON operators
- **Social Media Post Generation API**: Added POST /generate-social-post endpoint for generating social media posts from lyrics explanations
  - Accepts song_id, website_host, platforms (list), and target_language
  - Retrieves latest completed explanation data filtered by target_language
  - Generates platform-optimized posts for each platform in the list with engagement strategies and included links
  - Uses AI-powered content creation for buzz-worthy posts
  - Saves generated posts as JSON with platform keys in database
  - Includes platforms list in job extra_metadata
  - **New Core Module**: Enhanced `core/generate_social_post.py` with platform-specific generation
  - **Prompt**: Created `prompt/social_media_post_prompt.txt` with guidelines for attractive, consistent posts
- **Processing Result Edit Endpoints**: Added endpoints for editing and revising job results to support CMS functionality
  - **PUT /jobs/{job_id}/results/{result_id}**: Update processing result content and type
  - **POST /jobs/{job_id}/results/{result_id}/revise**: Submit AI-powered revision job for processing results
  - **GET /jobs/{job_id}/results/{result_id}/versions**: Get all versions of a result for version history
  - **Database Function**: Added `update_processing_result()` with retry logic and validation
  - Enables manual editing of lyrics, LRC content, explanations, and other processing outputs
  - Supports content management system requirements for result modification
- **Result Versioning System**: Implemented simplified versioning using existing multi-result capability
  - **Database Schema**: Added `selected` (boolean) and `change_description` (text) fields to `processing_result` table
  - **Versioning Logic**: Each edit creates new result record, marks as selected, deselects previous version
  - **Version History**: All result records for a job become version history with change descriptions
  - **Migration**: Alembic migration `023d17b06683` adds versioning fields with proper defaults
  - **API Updates**: All result responses now include `selected` and `change_description` fields
  - **Query Optimization**: Results ordered by selected status first, then creation date
  - **CMS Integration**: Version selector and history viewer support in content management interface
- **Database Field Rename**: Renamed 'album' column to 'album_name' in Song table for consistency with other field naming (following artist -> artist_name pattern)
  - Created Alembic migration `73f7c2d13d0d_rename_album_to_album_name.py`
  - Updated all SQLModel models, Pydantic models, API routes, database functions, and related code
  - Updated documentation and comments throughout the codebase
- **Development Guidelines**: All designs must be production-ready; use Context7 for documentation checks before implementation; leverage web search when needed
- **Memory Bank Maintenance**: Update memory bank and documentation after each completed task to maintain accurate project state
- **Database Query Fix**: Fixed issue in `get_songs_by_title_and_artist()` function where invalid SQLAlchemy query syntax caused "Boolean value of this clause is not defined" error

## Next Steps

- Expand support for additional AI task types
- Optimize performance for large-scale AI processing
- Add more language support for translation services
- Improve workflow configuration flexibility
- Enhance content management features