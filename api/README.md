# Music Lyrics Processing API

FastAPI server that exposes all core processing functions of the Music Lyrics Processing Pipeline as REST endpoints.

## Features

- **Authentication**: API key-based authentication via `X-API-Key` header
- **Database Storage**: All processing results stored in PostgreSQL database
- **Job Tracking**: Complete job status tracking and history
- **Rate Limiting**: Built-in rate limiting to prevent abuse
- **Production Ready**: CORS, error handling, logging, health checks
- **Docker Support**: Containerized deployment with docker-compose and PostgreSQL

## Quick Start

1. **Set Environment Variables**
   ```bash
   # Copy and edit .env file
   cp .env api/.env
   # Edit API_KEY and other settings
   ```

2. **Run with Docker Compose**
   ```bash
   cd api
   docker-compose up --build
   ```

3. **Access API**
   - API: http://localhost:8000
   - Documentation: http://localhost:8000/docs
   - Health Check: http://localhost:8000/health

## Endpoints

### POST /extract-metadata
Extract metadata from audio file.

**Request:**
- `file`: Audio file upload (FLAC, MP3, etc.)
- `artist` (optional): Artist name for S3 organization
- `title` (optional): Song title for S3 organization

**Response:**
```json
{
  "title": "Song Title",
  "artist": "Artist Name",
  "album_name": "Album Name",
  "genre": "Genre",
  "year": "2024",
  "track_number": "1"
}
```

### POST /identify-song
Identify song from ASR transcript.

**Request:**
- `transcript`: ASR transcript text
- `artist` (optional): Known artist name
- `title` (optional): Known song title
- `album_name` (optional): Known album name

**Response:**
```json
{
  "song_title": "Identified Song Title",
  "artist_name": "Identified Artist",
  "album_name": "Album Name",
  "confidence_score": 0.95,
  "native_language": "Japanese",
  "lyrics_content": "Lyrics text...",
  "lyrics_source_url": "https://...",
  "search_queries_used": ["query1", "query2"],
  "reasoning": "Explanation..."
}
```

### POST /generate-lrc
Generate synchronized LRC from lyrics and transcript.

**Request:**
- `asr_transcript`: Word-level timestamped transcript
- `lyrics_text`: Plain lyrics text
- `artist` (optional): Artist name for S3 organization
- `title` (optional): Song title for S3 organization

**Response:**
```json
{
  "lrc_content": "[00:00.00]Lyrics line 1\\n[00:05.23]Lyrics line 2..."
}
```

### POST /search-song-story
Search for song background story and music video.

**Request:**
- `artist`: Artist name
- `title`: Song title
- `language`: Native language

**Response:**
```json
{
  "background_story": "Song background story...",
  "music_video_url": "https://youtube.com/..."
}
```

### POST /explain-lyrics
Explain lyrics content in target language.

**Request:**
- `lrc_content`: LRC formatted lyrics
- `target_language`: Target language for explanation
- `artist` (optional): Artist name for S3 organization
- `title` (optional): Song title for S3 organization
- `song_story` (optional): JSON string with song story data

**Response:**
```json
{
  "explanation": "Detailed explanation in target language..."
}
```

### POST /translate-lrc
Translate LRC lyrics to target language.

**Request:**
- `lrc_content`: Original LRC content
- `target_language`: Target language
- `artist` (optional): Artist name for S3 organization
- `title` (optional): Song title for S3 organization
- `song_explanation` (optional): Song explanation text

**Response:**
```json
{
  "translated_lrc": "[00:00.00]Translated lyrics line 1..."
}
```

### POST /verify-timestamps
Verify and correct LRC timestamps using ASR transcript.

**Request:**
- `lrc_content`: LRC content to verify
- `asr_transcript`: Reference ASR transcript
- `artist` (optional): Artist name for database organization
- `title` (optional): Song title for database organization

**Response:**
```json
{
  "corrected_lrc": "[00:00.00]Corrected lyrics..."
}
```

### Job Management Endpoints

#### GET /jobs/{job_id}/status
Get processing job status.

**Response:**
```json
{
  "job_id": 123,
  "song_id": 456,
  "job_type": "generate_lrc",
  "status": "completed",
  "started_at": "2024-01-01T10:00:00Z",
  "completed_at": "2024-01-01T10:05:00Z",
  "error_message": null,
  "created_at": "2024-01-01T09:59:00Z"
}
```

#### GET /jobs/{job_id}/results
Get all processing results for a job.

**Response:**
```json
[
  {
    "id": 789,
    "job_id": 123,
    "step_name": "lrc",
    "content_type": "lrc",
    "content": "[00:00.00]Lyrics content...",
    "metadata": null,
    "created_at": "2024-01-01T10:05:00Z"
  }
]
```

#### GET /songs/{song_id}/jobs
Get all processing jobs for a song.

**Response:**
```json
[
  {
    "job_id": 123,
    "song_id": 456,
    "job_type": "generate_lrc",
    "status": "completed",
    "started_at": "2024-01-01T10:00:00Z",
    "completed_at": "2024-01-01T10:05:00Z",
    "error_message": null,
    "created_at": "2024-01-01T09:59:00Z"
  }
]
```

## Authentication

API key authentication is optional. If `API_KEY` is configured in `.env`, all endpoints will require the `X-API-Key` header:

```bash
curl -X POST "http://localhost:8000/extract-metadata" \
  -H "X-API-Key: your-api-key" \
  -F "file=@song.flac" \
  -F "artist=Artist Name" \
  -F "title=Song Title"
```

If `API_KEY` is not set, authentication is disabled and endpoints can be accessed without headers.

## Database Storage

All processing results are automatically stored in the PostgreSQL database. The system tracks:

- **Songs**: Unique song metadata (title, artist, album_name)
- **Processing Jobs**: Individual processing attempts with status tracking
- **Processing Results**: All generated content (lyrics, LRC files, explanations, etc.)

Database configuration in `.env`:
```bash
# Database Configuration (required)
DATABASE_HOST=postgres
DATABASE_PORT=5432
DATABASE_NAME=music_lyrics
DATABASE_USER=api_user
DATABASE_PASSWORD=api_password
```

## Rate Limiting

Rate limiting is optional and configurable. Set `ENABLE_RATE_LIMITING=false` in your `.env` file to disable rate limiting entirely.

When enabled, configure individual endpoint limits:

- `RATE_LIMIT_EXTRACT_METADATA`: Metadata extraction (default: 10/minute)
- `RATE_LIMIT_IDENTIFY_SONG`: Song identification (default: 10/minute)
- `RATE_LIMIT_GENERATE_LRC`: LRC generation (default: 10/minute)
- `RATE_LIMIT_SEARCH_STORY`: Song story search (default: 10/minute)
- `RATE_LIMIT_EXPLAIN_LYRICS`: Lyrics explanation (default: 10/minute)
- `RATE_LIMIT_TRANSLATE_LRC`: LRC translation (default: 10/minute)
- `RATE_LIMIT_VERIFY_TIMESTAMPS`: Timestamp verification (default: 10/minute)

Rate limit formats: `"10/minute"`, `"100/hour"`, `"60 per 1 minute"`, etc.

## Error Handling

The API returns appropriate HTTP status codes:
- `200`: Success
- `400`: Bad request
- `401`: Invalid API key
- `404`: Resource not found
- `429`: Rate limit exceeded
- `500`: Internal server error

Error responses include detailed error messages.

## Development

### Local Development
```bash
# Install dependencies
uv sync

# Run API server
uv run uvicorn api.main:app --reload
```

### Testing
```bash
# Run with docker-compose
cd api
docker-compose up --build

# Test endpoints
curl -X GET "http://localhost:8000/health"
```

## Configuration

All configuration is done via environment variables in `.env`:

### Database Configuration (Required)
- `DATABASE_HOST`: PostgreSQL host (default: postgres for docker-compose)
- `DATABASE_PORT`: PostgreSQL port (default: 5432)
- `DATABASE_NAME`: Database name (default: music_lyrics)
- `DATABASE_USER`: Database username (default: api_user)
- `DATABASE_PASSWORD`: Database password (default: api_password)

### API Configuration
- `API_KEY`: Optional API key for authentication (leave empty to disable)
- `ENABLE_RATE_LIMITING`: Enable rate limiting (default: true)
- `RATE_LIMIT_*`: Individual endpoint rate limits (see Rate Limiting section)

### LLM Configuration
- `LARGE_API_KEY`: API key for large language model
- `LARGE_BASE_URL`: Base URL for large language model API
- `LARGE_MODEL`: Model name for large language model

## Production Deployment

1. Update `.env` with production database credentials
2. Build and run with docker-compose (includes PostgreSQL)
3. Set up reverse proxy (nginx) for SSL termination
4. Configure monitoring and logging
5. Set up database backups and maintenance
6. Configure connection pooling for high traffic