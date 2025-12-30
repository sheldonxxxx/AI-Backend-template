# Agent Utils

## Overview

The `utils/agent_utils.py` module provides utilities for integrating Pydantic AI agents with the AI Agent Backend Template. It handles agent creation, MCP server management, search capabilities, and robust error handling with recovery mechanisms for API failures.

This module serves as the core infrastructure for AI-powered operations in the backend, including content identification, context search, content generation, and translation tasks.

## Backend Integration

This module is used throughout the backend for:

- **Content Identification**: `basic_search_agent_call` with search recovery
- **Content Generation**: Agent-based content creation with error handling
- **Translation**: Multi-language content translation with retry mechanisms
- **Search Operations**: MCP server integration for web search capabilities

## Technical Implementation

### Dependencies

- pydantic-ai>=1.0.0 (agent framework)
- asyncio, threading (concurrent operations)
- pydantic (data validation)
- utils/logging_config (centralized logging)
- utils/utils (LLM configuration)

### Key Components

#### Agent Creation Functions

- `prepare_agent()`: Configures Pydantic AI agents with OpenAI providers
- `init_search_agent()`: Creates search-enabled agents with MCP integration
- `basic_search_agent_call()`: Main entry point with recovery mechanisms

#### MCP Server Management

- `get_searxng_mcp()`: SearXNG search server connection
- `get_n8n_mcp()`: N8N workflow server connection

#### Error Handling

- `search_agent_recovery()`: Fallback processing for usage limits
- ModelHTTPError handling for context size errors with automatic retry

### Error Recovery Mechanisms

The module implements sophisticated error recovery:

1. **Usage Limit Exceeded**: Falls back to context-based recovery
2. **Context Size Errors**: Modifies message history and retries
3. **Search Failures**: Implements retry logic with MCP servers

## Usage Examples

### Basic Agent Call with Recovery

```python
from utils.agent_utils import basic_search_agent_call

result = basic_search_agent_call(
    system_prompt="Identify the content from input",
    output_type=ContentIdentification,
    user_prompt="Here is the content..."
)
```

### Agent Creation

```python
from utils.agent_utils import init_search_agent

agent = init_search_agent(
    system_prompt="You are a content expert",
    output_type=ContentResult
)
```

## API Reference

### basic_search_agent_call(system_prompt, output_type, user_prompt, model_prefix='LARGE', model_name=None, **agent_kwargs)

Creates a Pydantic AI agent with automatic recovery for search operations.

**Parameters:**
- `system_prompt` (str): Agent behavior instructions
- `output_type` (Any): Pydantic model for structured output
- `user_prompt` (str): User input for processing
- `model_prefix` (str): Model configuration prefix
- `model_name` (Optional[str]): Specific model name
- `**agent_kwargs`: Additional agent configuration

**Returns:**
- `Optional[AgentRunResult]`: Successful result or None on failure

**Raises:**
- Propagates unhandled ModelHTTPError exceptions

**Notes:**
- Implements recovery for UsageLimitExceeded and context size errors
- Uses MCP servers for search capabilities
- Applies default usage limits

### prepare_agent(base_url, api_key, model, provider_kwargs=None, modelsettings_kwargs=None, chatmodel_kwargs=None, **agent_kwargs)

Prepares a configured Pydantic AI agent with OpenAI provider.

**Parameters:**
- `base_url` (str): API base URL
- `api_key` (str): Authentication key
- `model` (str): Model name
- `provider_kwargs` (dict): Provider configuration
- `modelsettings_kwargs` (dict): Model settings
- `chatmodel_kwargs` (dict): Chat model options
- `**agent_kwargs`: Agent constructor arguments

**Returns:**
- `Agent`: Configured Pydantic AI agent

### init_search_agent(system_prompt, output_type, model_prefix='LARGE', model_name=None)

Initializes an agent with search capabilities.

**Parameters:**
- `system_prompt` (str): System instructions
- `output_type` (Any): Output model type
- `model_prefix` (str): Configuration prefix
- `model_name` (Optional[str]): Specific model

**Returns:**
- `Agent`: Search-enabled agent

### search_agent_recovery(system_prompt, output_type, messages, model_prefix='LARGE', model_name=None)

Attempts recovery using captured message context.

**Parameters:**
- `system_prompt` (str): Recovery instructions
- `output_type` (Any): Expected output type
- `messages` (List): Captured message history
- `model_prefix` (str): Model prefix
- `model_name` (Optional[str]): Model name

**Returns:**
- `Optional[AgentRunResult]`: Recovery result or None

### get_searxng_mcp()

Creates SearXNG MCP server connection.

**Returns:**
- `MCPServerStreamableHTTP | MCPServerStdio`: MCP server instance

### get_n8n_mcp()

Creates N8N MCP server connection.

**Returns:**
- `MCPServerStreamableHTTP`: MCP server instance

### get_default_usage_limit()

Returns default usage limits.

**Returns:**
- `UsageLimits`: Default limits (20 requests)

## Troubleshooting

### Common Issues

#### Context Size Errors

**Symptom:** ModelHTTPError with type 'exceed_context_size_error'

**Solution:** The module automatically handles this by modifying the last message and retrying. If persistent, consider reducing input size or using smaller models.

#### Usage Limit Exceeded

**Symptom:** UsageLimitExceeded exception

**Solution:** Automatic fallback to recovery agent. Monitor API usage and adjust limits if needed.

#### MCP Server Connection Failures

**Symptom:** Connection errors to SearXNG or N8N

**Solution:** Check environment variables MCP_SEARXNG_SERVER_URL, SEARXNG_URL, MCP_N8N_SERVER_URL

#### Search Failures

**Symptom:** No results from search operations

**Solution:** The SearxngLimitingToolset implements automatic retry. Check MCP server availability.

### Logging

All operations are logged with appropriate levels:
- INFO: Successful operations
- WARNING: Recoverable errors
- ERROR: Critical failures

Check logs for detailed error information and recovery attempts.