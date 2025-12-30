# Tasks: AI Agent Backend Template

## Adding New AI Task Types
**Last performed:** Initialization
**Files to modify:**
- `core/` - Add new processing module
- `api/tasks.py` - Add Celery task definition
- `api/routes/` - Add API endpoint if needed

**Steps:**
1. Create new core module for the AI task
2. Define Celery task in `api/tasks.py`
3. Add API endpoint in appropriate route file
4. Update database models if needed
5. Test the new task integration

**Important notes:**
- Follow existing patterns for error handling and logging
- Ensure proper input validation
- Add appropriate database models for results
- Update documentation after implementation

## Adding New Translation Languages
**Last performed:** Initialization
**Files to modify:**
- `translate_lrc.py` - Update target language parameter
- `process_lyrics.py` - Update language in batch processing

**Steps:**
1. Update the target language parameter in the translation function
2. Adjust the prompt in `translate_lrc.py` to support the new language
3. Test with sample LRC files to ensure proper translation

**Important notes:**
- Ensure the LLM supports the target language
- Maintain LRC format during translation
- Preserve timestamps and metadata lines