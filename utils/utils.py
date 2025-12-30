#!/usr/bin/env python3
"""
Shared utility functions for the AI Agent Backend Template.

This module provides essential utility functions used throughout the backend
for file operations, path management, data validation, and configuration.
For comprehensive documentation, see: docs/modules/utils.md

Core Functionality Areas:
- File System Operations (discovery, path management, I/O)
- Data Processing (parsing, conversion, validation)
- Configuration Management (environment variables, API settings)
- Output Management (CSV generation, directory handling)
- Content Processing (structured data manipulation)

Dependencies:
- pathlib (modern path handling)
- typing (type hints)
- utils/logging_config (backend logging)
- csv (CSV file generation)

Used By: All backend modules for shared functionality
"""
import os
import re
import json
import argparse
from pathlib import Path
from typing import List, Dict, Optional
from types import SimpleNamespace
from datetime import datetime
import time
from pydantic import BaseModel, Field

from .logging_config import get_logger

logger = get_logger(__name__)

PROMPT_DIR = Path(__file__).parent.parent / "prompt"


class ProcessingResults(BaseModel):
    """
    Manages processing results and metadata for a single file in the AI agent pipeline.

    Tracks the status of each processing step, timing information, and final results.
    Provides methods to create new instances and finalize processing with timing data.

    Attributes:
        filename (str): Name of the input file
        file_path (str): Full path to the input file
        target_language (str): Target language for processing
        content_language (str): Language of the content
        processing_start_time (str): ISO timestamp when processing started
        start_time (float): Start time in seconds for duration calculation
        Various success flags for each processing step
        Metadata fields (title, creator, category, etc.)
        Overall success and error information
    """

    # File information
    filename: str = Field(description="Name of the input file")
    file_path: str = Field(description="Full path to the input file")
    target_language: str = Field(default="", description="Target language")
    song_language: str = Field(
        default="", description="Language of the song (e.g., Japanese)"
    )
    processing_start_time: str = Field(
        default_factory=lambda: datetime.now().isoformat(),
        description="ISO timestamp when processing started",
    )
    start_time: float = Field(
        description="Start time in seconds for duration calculation"
    )

    # Step results
    metadata_success: bool = Field(
        default=False, description="Whether metadata extraction succeeded"
    )
    metadata_song_title: str = Field(default="", description="Song title from metadata")
    metadata_artist: str = Field(default="", description="Artist name from metadata")
    metadata_album: str = Field(default="", description="Album name from metadata")
    metadata_genre: str = Field(default="", description="Genre from metadata")
    metadata_year: str = Field(default="", description="Year from metadata")
    metadata_track_number: str = Field(
        default="", description="Track number from metadata"
    )

    vocals_separation_success: bool = Field(
        default=False, description="Whether vocal separation succeeded"
    )

    transcription_success: bool = Field(
        default=False, description="Whether transcription succeeded"
    )

    lyrics_search_success: bool = Field(
        default=False, description="Whether lyrics search succeeded"
    )

    # Story search results
    story_search_success: bool = Field(
        default=False, description="Whether story search succeeded"
    )

    lrc_generation_success: bool = Field(
        default=False, description="Whether LRC generation succeeded"
    )

    timestamp_verification_success: bool = Field(
        default=False, description="Whether timestamp verification succeeded"
    )

    translation_success: bool = Field(
        default=False, description="Whether translation succeeded"
    )

    explanation_success: bool = Field(
        default=False, description="Whether explanation succeeded"
    )

    song_story_search_success: bool = Field(
        default=False, description="Whether song story search succeeded"
    )

    # Overall results
    overall_success: bool = Field(
        default=False, description="Overall processing success"
    )
    processing_end_time: str = Field(
        default="", description="ISO timestamp when processing ended"
    )
    processing_duration_seconds: float = Field(
        default=0.0, description="Total processing duration in seconds"
    )
    error_message: str = Field(
        default="", description="Error message if processing failed"
    )

    @classmethod
    def create(cls, input_file: Path, start_time: float) -> "ProcessingResults":
        """Create a new ProcessingResults instance with initial values."""
        return cls(
            filename=input_file.name,
            file_path=str(input_file),
            processing_start_time=datetime.now().isoformat(),
            start_time=start_time,
        )

    def finalize(self):
        """Finalize results with timing information."""
        end_time = time.time()
        self.processing_end_time = datetime.now().isoformat()
        self.processing_duration_seconds = end_time - self.start_time


def ensure_output_directory(output_dir: str) -> bool:
    """
    Create output directory if it doesn't exist.

    Args:
        output_dir (str): Output directory path

    Returns:
        bool: True if directory exists or was created successfully
    """
    try:
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        return True
    except Exception as e:
        logger.exception(f"Failed to create output directory {output_dir}: {e}")
        return False


def load_prompt_template(prompt_file: str, **kwargs) -> str | None:
    """
    Load prompt template from file and format it with provided keyword arguments.

    Args:
        prompt_file_path (str): Path to the prompt template file
        **kwargs: Keyword arguments for formatting the template

    Returns:
        str | None: Formatted content of the prompt template file, or None if error occurred
    """
    try:
        # Load prompt template from file
        prompt_file_path = PROMPT_DIR / prompt_file
        with open(prompt_file_path, "r", encoding="utf-8") as f:
            template = f.read()
        if kwargs:
            return template.format(**kwargs)
        else:
            return template
    except Exception as e:
        logger.exception(f"Error loading prompt template from {prompt_file_path}: {e}")
        return None


def read_file(file_path: str | Path) -> str:
    """
    Read file and return its content as a string.

    Args:
        file_path (str): Path to the LRC file

    Returns:
        str: Content of the LRC file
    """
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def write_file(file_path: str, content: str | dict) -> bool:
    """
    Write content to a file.

    Args:
        file_path (str): Path to the file
        content (str | dict): Content to write to the file (string or dict for JSON)

    Returns:
        bool: True if writing was successful, False otherwise
    """
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            if isinstance(content, dict):
                json.dump(content, f, ensure_ascii=False, indent=2)
            else:
                f.write(content)
        return True
    except Exception as e:
        logger.exception(f"Error writing to file {file_path}: {e}")
        return False


def get_prompt_file_for_language(target_language: str, task: str) -> str:
    """
    Get the appropriate prompt file name for the target language.

    Args:
        target_language (str): Target language for translation/explanation
        task (str): Task type, either "translation", "explanation", or "explanation_revision"

    Returns:
        str: Prompt file name for the language
    """
    if task == "explanation":
        # Map language names to explanation prompt file names
        language_prompt_map = {
            "Traditional Chinese": "lrc_explanation_traditional_chinese_prompt.txt",
            # Add more specific language prompts here as they are created
            # "English": "lrc_explanation_english_prompt.txt",
            # "Japanese": "lrc_explanation_japanese_prompt.txt",
        }
        # Use specific prompt if available, otherwise use generic explanation prompt
        return language_prompt_map.get(target_language, "lrc_explanation_prompt.txt")
    elif task == "explanation_revision":
        # Map language names to explanation revision prompt file names
        language_prompt_map = {
            "Traditional Chinese": "lrc_explanation_revision_traditional_chinese_prompt.txt",
            # Add more specific language prompts here as they are created
            # "English": "lrc_explanation_revision_english_prompt.txt",
            # "Japanese": "lrc_explanation_revision_japanese_prompt.txt",
        }
        # Use specific prompt if available, otherwise use generic revision prompt
        return language_prompt_map.get(
            target_language, "lrc_explanation_revision_prompt.txt"
        )
    else:
        # Map language names to translation prompt file names
        language_prompt_map = {
            "Traditional Chinese": "lrc_traditional_chinese_prompt.txt",
            # Add more specific language prompts here as they are created
            # "English": "lrc_english_prompt.txt",
            # "Japanese": "lrc_japanese_prompt.txt",
        }
        # Use specific prompt if available, otherwise use generic prompt
        return language_prompt_map.get(
            target_language, "lrc_generic_translation_prompt.txt"
        )


def get_llm_config(prefix: str) -> Dict[str, str]:
    """
    Get API configuration from environment variables with proper validation.

    Args:
        prefix (str): Prefix for environment variable names (e.g., "LARGE", "SMALL")

    Returns:
        Dict[str, str]: Dictionary containing base_url, api_key, and model

    Raises:
        ValueError: If required environment variables are not set
    """
    return {
        "base_url": os.getenv(f"{prefix}_BASE_URL"),
        "api_key": os.getenv(f"{prefix}_API_KEY"),
        "model": os.getenv(f"{prefix}_MODEL"),
    }


def get_default_target_language() -> str:
    """
    Get default target language from environment variable.

    Returns:
        str: Target language from DEFAULT_TARGET_LANGUAGE env var, or "English" if not set
    """
    return os.getenv("DEFAULT_TARGET_LANGUAGE", "English")


def get_base_argparser(description: str) -> argparse.ArgumentParser:
    """
    Create a base argument parser with common arguments.

    Returns:
        argparse.ArgumentParser: Configured argument parser
    """
    parser = argparse.ArgumentParser(
        description=description,
    )

    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging level (default: INFO)",
    )

    parser.add_argument(
        "--logfire",
        action="store_true",
        help="Enable Logfire logging if set",
    )
    parser.add_argument(
        "--recompute",
        action="store_true",
        help="Force recomputation even if output files exist",
    )

    return parser


def free_gpu_memory():
    """
    Free up GPU memory by clearing cache.

    Attempts to run garbage collection and clear PyTorch GPU cache if available.
    Silently ignores errors if PyTorch is not installed or GPU operations fail.
    """
    try:
        import gc
        import torch

        gc.collect()

        if torch.cuda.is_available():
            torch.cuda.empty_cache()
            logger.info("Cleared GPU cache to free up memory.")
    except Exception:
        pass


def download_file_from_url(
    url: str, output_path: Optional[Path] = None
) -> bytes | Path:
    """
    Download file content from a URL.

    For large files, provide output_path to stream directly to disk.
    For small files, returns bytes content.

    Args:
        url (str): URL to download the file from
        output_path (Optional[Path]): If provided, stream to this file path

    Returns:
        bytes | Path: File content as bytes (small files) or Path to downloaded file (large files)

    Raises:
        requests.HTTPError: If the request fails with an HTTP error
        requests.RequestException: For other request-related errors
    """
    import requests

    if output_path:
        # Stream large files directly to disk
        with requests.get(url, stream=True) as response:
            response.raise_for_status()
            with open(output_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
        return output_path
    else:
        # For small files, return content as bytes
        response = requests.get(url)
        response.raise_for_status()
        return response.content


def validate_url_path(text: str, max_length: int = 100) -> str:
    """
    Sanitize text to create a valid URL path component.

    Supports Unicode characters (Japanese, Chinese, etc.) while ensuring URL safety.

    Args:
        text: Input text to sanitize
        max_length: Maximum length for the URL path (default: 100)

    Returns:
        Sanitized text safe for use as URL path
    """
    if not text:
        return "untitled"

    # Replace spaces and underscores with hyphens
    text = re.sub(r"[\s_]+", "-", text)

    # Remove problematic characters but keep Unicode letters, numbers, and hyphens
    # Define allowed characters: letters (ASCII + Unicode), numbers, and hyphens
    def is_allowed_char(char):
        return (
            char.isalpha()  # Any Unicode letter
            or char.isdigit()  # Any Unicode number
            or char == "-"
        )

    # Filter out non-allowed characters
    text = "".join(char for char in text if is_allowed_char(char))

    # Replace multiple consecutive hyphens with single hyphen
    text = re.sub(r"-+", "-", text)

    # Remove leading and trailing hyphens
    text = text.strip("-")

    # If empty after cleaning, use default
    if not text:
        return "untitled"

    # Convert to lowercase for consistency (handles Latin characters)
    # Note: This doesn't affect non-Latin Unicode characters
    text = text.lower()

    # Truncate to max length while preserving word boundaries
    if len(text) > max_length:
        text = text[:max_length]
        # Remove trailing hyphen if present
        text = text.rstrip("-")
        # If we ended up with empty string, take first 50 chars
        if not text:
            text = text[:50]

    return text