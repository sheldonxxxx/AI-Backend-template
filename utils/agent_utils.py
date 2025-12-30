#!/usr/bin/env python3
"""
Agent utilities for Pydantic AI integration and MCP server management.

This module provides utilities for creating and managing Pydantic AI agents,
including search capabilities through MCP servers, content processing,
and agent configuration with proper error handling and recovery mechanisms.

Key Features:
- Pydantic AI agent creation with OpenAI provider configuration
- MCP server integration with result limiting and error handling
- Web content extraction and cleaning utilities
- Search agent recovery mechanisms for graceful degradation
- Configurable concurrency control and usage limits

Dependencies:
- pydantic-ai>=1.0.0 (agent creation and management)
- asyncio, threading (concurrent operations)
- pydantic (data validation for recovery mechanisms)
- utils/logging_config (backend logging)
- utils/utils (LLM configuration utilities)

Backend Integration: Provides agent infrastructure for AI agent backend
"""

import os
from typing import Any, List, Optional

from pydantic import Field
from pydantic_ai import Agent
from pydantic_ai.mcp import MCPServerStreamableHTTP
from pydantic_ai.models.instrumented import InstrumentationSettings
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider
from pydantic_ai.run import AgentRunResult
from pydantic_ai.settings import ModelSettings
from pydantic_ai.usage import UsageLimits
from pydantic_ai import capture_run_messages, ModelRequest
from pydantic_ai.exceptions import UsageLimitExceeded, ModelHTTPError

from .logging_config import get_logger
from .utils import get_llm_config

logger = get_logger(__name__)

# ============================================================================
# MCP Server Management Functions
# ============================================================================


def get_n8n_mcp() -> MCPServerStreamableHTTP:
    # Try HTTP-based connection first
    mcp_server_url = os.getenv("MCP_N8N_SERVER_URL")
    if mcp_server_url:
        logger.info(f"Using N8N MCP server URL from environment: {mcp_server_url}")
        return MCPServerStreamableHTTP(mcp_server_url, max_retries=3)
    else:
        raise ValueError("MCP_N8N_SERVER_URL environment variable is required")


# ============================================================================
# Usage Management Functions
# ============================================================================


def get_default_usage_limit() -> UsageLimits:
    """
    Get default usage limits for agent operations.

    Returns:
        UsageLimits: Default usage limits configuration with request limit of 20

    Note:
        Default limit prevents excessive API usage while allowing sufficient
        operations for typical lyrics processing workflows
    """
    return UsageLimits(request_limit=20)


# ============================================================================
# Agent Configuration Functions
# ============================================================================


def prepare_agent(
    base_url: str,
    api_key: str,
    model: str,
    provider_kwargs: dict = None,
    modelsettings_kwargs: dict = None,
    chatmodel_kwargs: dict = None,
    **agent_kwargs,
) -> Agent:
    """
    Prepare a Pydantic AI Agent with OpenAI provider and model configuration.

    Creates a fully configured Pydantic AI agent with OpenAI provider, model settings,
    and instrumentation. Provides sensible defaults while allowing extensive customization
    through optional parameters.

    Args:
        base_url (str): Base URL for the OpenAI-compatible API
        api_key (str): API key for authentication
        model (str): Model name to use for generation
        provider_kwargs (dict, optional): Additional keyword arguments for OpenAIProvider
        modelsettings_kwargs (dict, optional): Additional keyword arguments for ModelSettings
        chatmodel_kwargs (dict, optional): Additional keyword arguments for OpenAIChatModel
        **agent_kwargs: Additional keyword arguments for Agent constructor

    Returns:
        Agent: Configured Pydantic AI Agent instance with instrumentation and retries

    Note:
        Sets sensible defaults:
        - max_tokens: 10000 (prevents excessive token usage)
        - retries: 3 (robust error handling)
        - instrumentation: Enabled with content inclusion
        - Request limit: 20 requests by default

    Example:
        >>> agent = prepare_agent(
        ...     base_url="https://api.openai.com/v1",
        ...     api_key="your-api-key",
        ...     model="gpt-4",
        ...     instructions="You are a helpful assistant"
        ... )
    """
    # Initialize mutable defaults to avoid shared state issues
    if provider_kwargs is None:
        provider_kwargs = {}
    if modelsettings_kwargs is None:
        modelsettings_kwargs = {}
    if chatmodel_kwargs is None:
        chatmodel_kwargs = {}

    # Create OpenAI provider with custom configuration
    openai_provider = OpenAIProvider(
        base_url=base_url, api_key=api_key, **provider_kwargs
    )

    # Set default max_tokens to prevent excessive token usage
    if "max_tokens" not in modelsettings_kwargs:
        modelsettings_kwargs["max_tokens"] = 10000

    # Create model settings
    settings = ModelSettings(**modelsettings_kwargs)

    # Create OpenAI model with the provider
    model_instance = OpenAIChatModel(
        model, provider=openai_provider, settings=settings, **chatmodel_kwargs
    )

    # Configure instrumentation for debugging and monitoring
    instrumentation_settings = InstrumentationSettings(include_content=True)

    # Create Pydantic AI agent with retry configuration
    return Agent(
        model_instance, instrument=instrumentation_settings, retries=3, **agent_kwargs
    )


def init_search_agent(
    system_prompt: str,
    output_type: str,
    model_prefix: str = "LARGE",
    model_name: Optional[str] = None,
) -> Agent:
    """
    Initialize a Pydantic AI Agent with search capabilities and default configuration.

    Creates a complete agent setup with SearXNG search integration, result limiting,
    and default model configuration. Optimized for lyrics processing pipeline workflows.

    Args:
        system_prompt (str): System prompt defining agent behavior and instructions
        output_type (str): Expected output type for the agent (Pydantic model or string)
        model_prefix (str): Prefix for environment variables (LARGE or SMALL)
        model_name (str, optional): Optional model name to use instead of default

    Returns:
        Agent: Fully configured Pydantic AI agent with search tools and instrumentation

    Note:
        Uses default LLM configuration from utils.get_llm_config("BASE")
        Applies content thinking disablement for optimal performance
        Integrates with SearXNG MCP server for web search capabilities

    Example:
        >>> agent = init_search_agent(
        ...     system_prompt="You help identify songs from lyrics",
        ...     output_type=SongIdentification,
        ... )
    """
    # Get default LLM configuration
    config = get_llm_config(model_prefix)

    # Use provided model_name if specified, otherwise use default from config
    model_to_use = model_name if model_name else config["model"]

    # Configure search toolsets with result limiting
    toolsets = []
    toolsets.append(get_n8n_mcp())

    # Create agent with search capabilities
    return prepare_agent(
        config["base_url"],
        config["api_key"],
        model_to_use,
        instructions=system_prompt,
        toolsets=toolsets,
        output_type=output_type,
        modelsettings_kwargs={
            "extra_body": {
                "enable_thinking": False,  # Optimized for Qwen models
            }
        },
    )


def search_agent_recovery(
    system_prompt: str,
    output_type: Any,
    messages: List,
    model_prefix: str = "LARGE",
    model_name: Optional[str] = None,
) -> Optional[AgentRunResult]:
    """
    Attempt recovery of failed search operations using captured context.

    Provides graceful degradation when search operations exceed usage limits
    by attempting to generate results from previously gathered information.
    Creates a fallback result type to assess recovery success.

    Args:
        system_prompt (str): System prompt for the recovery agent
        output_type (Any): Expected output type (Pydantic model class)
        messages (List): Captured message history from failed search attempt
        model_prefix (str): Prefix for environment variables (LARGE or SMALL)
        model_name (str, optional): Optional model name to use instead of default

    Returns:
        Optional[AgentRunResult]: Recovery result if successful, None if recovery failed

    Note:
        - Disables search capabilities in recovery agent to prevent further limit exhaustion
        - Uses success flag in fallback result to determine if recovery was viable
        - Logs recovery attempts and failures for monitoring

    Example:
        >>> result = search_agent_recovery(
        ...     system_prompt="Complete the song identification using available context",
        ...     output_type=SongIdentification,
        ...     messages=captured_messages
        ... )
    """
    try:
        logger.info("Attempting recovery using captured message context")

        # Create fallback result type to assess recovery viability
        class FallbackResult(output_type):
            success: bool = Field(
                description="Was the output successfully created using the gathered information?"
            )

        # Initialize recovery agent without search capabilities
        recovery_agent = init_search_agent(
            system_prompt,
            FallbackResult,
            model_prefix=model_prefix,
            model_name=model_name,
        )

        # Attempt recovery with captured context
        recovery_prompt = (
            "Search has exceeded the maximum usage limit. "
            "Please try to output using the gathered information. "
            "If the information is insufficient, please set success to False."
        )
        recovery_result = recovery_agent.run_sync(
            recovery_prompt, message_history=messages
        )

        # Process recovery result
        if recovery_result and recovery_result.output:
            # Check if recovery was successful
            if not recovery_result.output.success:
                logger.warning("Recovery attempt indicates insufficient information")
                return None

            logger.info("Recovery attempt successful")
            return recovery_result
        else:
            logger.error("Recovery attempt failed - no valid result returned")
            return None

    except Exception as recovery_error:
        logger.exception(f"Recovery attempt failed: {recovery_error}")
        return None


def search_agent_context_recovery(
    agent: Agent,
    error_message: str,
    captured_messages: List,
):
    if (
        hasattr(error_message, "body")
        and isinstance(error_message.body, dict)
        and error_message.body.get("type") == "exceed_context_size_error"
    ):
        logger.warning("Context size exceeded, attempting retry with modified message")
        if captured_messages:
            # Modify the last message in captured_messages
            last_msg = captured_messages[-1]
            if isinstance(last_msg, ModelRequest) and last_msg.parts:
                last_part = last_msg.parts[-1]
                if hasattr(last_part, "content"):
                    last_part.content = "Tool return caused 'exceed context size error', please retry with a different tool call"
                    logger.info(
                        "Retrying agent run after modifying last message to avoid context size error"
                    )
                    return agent.run_sync(
                        message_history=captured_messages,
                        usage_limits=get_default_usage_limit(),
                    )
        else:
            logger.error("Failed to modify last message for retry, aborting recovery")
            
        return None


def basic_search_agent_call(
    system_prompt: str,
    output_type: Any,
    user_prompt: str,
    model_prefix: str = "LARGE",
    model_name: Optional[str] = None,
    **agent_kwargs,
) -> Optional[AgentRunResult]:
    """
    Create a basic Pydantic AI agent with recovery mechanism for search operations.

    Combines standard agent initialization with automatic recovery attempts
    when search operations exceed usage limits. Provides robust handling
    for lyrics processing workflows requiring search capabilities.

    Args:
        system_prompt (str): System prompt defining agent behavior
        output_type (Any): Expected output type (Pydantic model class)
        user_prompt (str): User prompt to provide context for the agent
        model_prefix (str): Prefix for environment variables (LARGE or SMALL)
        model_name (str, optional): Optional model name to use instead of default
        **agent_kwargs: Additional keyword arguments for agent initialization

    Returns:
        Optional[AgentRunResult]: Agent result if successful, None if both initial and recovery attempts fail

    Example:
        >>> result = basic_agent_with_recovery(
        ...     system_prompt="Identify the song from the lyrics",
        ...     output_type=SongIdentification,
        ...     user_prompt="Here are the lyrics..."
        ... )
    """
    try:
        # Initialize primary agent with search capabilities

        agent = init_search_agent(
            system_prompt,
            output_type,
            model_prefix=model_prefix,
            model_name=model_name,
            **agent_kwargs,
        )

        with capture_run_messages() as messages:
            try:
                # Run primary agent
                return agent.run_sync(
                    user_prompt, usage_limits=get_default_usage_limit()
                )
            except UsageLimitExceeded as e:
                logger.error(f"Usage limit exceeded while running primary agent: {e}")
                # Attempt recovery using captured messages
                recovery_result = search_agent_recovery(
                    system_prompt, output_type, messages, model_prefix=model_prefix
                )
                if recovery_result:
                    logger.info(
                        "Recovered song identification result after usage limit exceeded"
                    )
                    return recovery_result
                else:
                    return None
            except ModelHTTPError as e:
                result = search_agent_context_recovery(agent, e, messages)
                if result:
                    return result
                else:
                    raise

    except Exception as e:
        logger.exception(f"Error during agent operation with recovery: {e}")
        return None
