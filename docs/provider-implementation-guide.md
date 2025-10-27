# Provider System Implementation Guide

## Overview

The Trading Agents system now supports multiple LLM providers through a unified abstraction layer. This guide provides comprehensive documentation for implementing, using, and extending the provider system.

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Provider Interface](#provider-interface)
3. [Available Providers](#available-providers)
4. [Configuration System](#configuration-system)
5. [Integration Examples](#integration-examples)
6. [Best Practices](#best-practices)
7. [Troubleshooting](#troubleshooting)
8. [Performance Optimization](#performance-optimization)

## Architecture Overview

### Provider Abstraction Layer

The provider system is built around a clean abstraction that separates LLM interactions from business logic:

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Business     │    │   Provider       │    │   LLM Service   │
│   Logic        │───▶│   Registry       │───▶│   (OpenAI/      │
│   (Agents)     │    │                  │    │    Chutes.ai)  │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                              │
                              ▼
                       ┌──────────────────┐
                       │   Provider       │
                       │   Interface      │
                       │   (Base Class)   │
                       └──────────────────┘
```

### Key Components

1. **BaseProvider**: Abstract base class defining the provider interface
2. **Provider Registry**: Dynamic registration and management of providers
3. **Configuration System**: Multi-provider configuration management
4. **Error Handling**: Comprehensive exception hierarchy
5. **Performance Monitoring**: Built-in performance tracking

## Provider Interface

### BaseProvider Class

All providers must implement the `LLMProvider` abstract base class:

```python
from tradingagents.providers.base import LLMProvider, LLMModel, LLMResponse

class CustomProvider(LLMProvider):
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
    
    def _validate_config(self) -> None:
        # Validate provider-specific configuration
        pass
    
    def get_models(self) -> Dict[str, List[LLMModel]]:
        # Return available models grouped by type
        pass
    
    def invoke(self, model: str, prompt: str, **kwargs) -> LLMResponse:
        # Invoke the LLM with given prompt
        pass
    
    def get_embedding(self, text: str, model: Optional[str] = None) -> List[float]:
        # Generate embeddings for text
        pass
```

### Required Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `_validate_config()` | Validate provider configuration | `None` |
| `get_models()` | Get available models | `Dict[str, List[LLMModel]]` |
| `invoke()` | Generate text completion | `LLMResponse` |
| `get_embedding()` | Generate text embeddings | `List[float]` |

### Optional Methods

| Method | Purpose | Default |
|--------|---------|---------|
| `test_connection()` | Test provider connectivity | Auto-implemented |
| `supports_streaming()` | Check streaming support | `False` |
| `supports_embeddings()` | Check embedding support | `True` |
| `estimate_cost()` | Estimate API costs | `None` |

## Available Providers

### OpenAI Provider

The default provider for OpenAI-compatible models.

**Configuration:**
```yaml
providers:
  openai:
    api_key: ${OPENAI_API_KEY}
    base_url: https://api.openai.com/v1  # Optional
    timeout: 30  # Optional
```

**Models:**
- **Quick Think**: `gpt-3.5-turbo`, `gpt-4`
- **Deep Think**: `gpt-4`, `gpt-4-turbo`
- **Embeddings**: `text-embedding-ada-002`

### Chutes.ai Provider

New provider for Chutes.ai models with UUID-based identification.

**Configuration:**
```yaml
providers:
  chutes:
    api_key: ${CHUTES_API_KEY}
    base_url: https://api.chutes.ai/v1  # Optional
    timeout: 30  # Optional
```

**Models:**
- **Quick Think**: UUID-based models (e.g., `aa5ff190-f995-5edf-9331-ea8fc5734f3e`)
- **Deep Think**: UUID-based models with higher capacity
- **Embeddings**: Not supported (falls back to OpenAI)

## Configuration System

### Environment Variables

The system supports both environment variables and YAML configuration:

```bash
# OpenAI Configuration
export OPENAI_API_KEY="your-openai-api-key"

# Chutes.ai Configuration
export CHUTES_API_KEY="your-chutes-api-key"

# Default Provider
export DEFAULT_PROVIDER="openai"
```

### YAML Configuration

Create `config/llm_providers.yaml`:

```yaml
providers:
  openai:
    api_key: ${OPENAI_API_KEY}
    base_url: https://api.openai.com/v1
    timeout: 30
    models:
      quick_think: ["gpt-3.5-turbo", "gpt-4"]
      deep_think: ["gpt-4", "gpt-4-turbo"]
  
  chutes:
    api_key: ${CHUTES_API_KEY}
    base_url: https://api.chutes.ai/v1
    timeout: 30
    models:
      quick_think: ["auto-discover"]
      deep_think: ["auto-discover"]

default_provider: "openai"
fallback_provider: "openai"
```

### Configuration Priority

1. Environment variables (highest priority)
2. YAML configuration files
3. Default values (lowest priority)

## Integration Examples

### CLI Integration

**Basic Usage:**
```bash
# Use OpenAI model (default)
python cli/main.py --model gpt-4 --prompt "Analyze AAPL stock"

# Use Chutes.ai model
python cli/main.py --model aa5ff190-f995-5edf-9331-ea8fc5734f3e --prompt "Analyze AAPL stock"

# Explicit provider selection
python cli/main.py --provider chutes --model aa5ff190-f995-5edf-9331-ea8fc5734f3e --prompt "Analyze AAPL stock"
```

**Configuration Validation:**
```bash
# Test provider configuration
python cli/main.py --test-provider openai
python cli/main.py --test-provider chutes

# List available models
python cli/main.py --list-models
```

### Web UI Integration

**Model Selection:**
```python
# In web UI callbacks
def update_model_options():
    """Update model dropdown with available providers"""
    registry = ProviderRegistry()
    models = registry.get_all_models()
    
    options = []
    for provider_name, model_dict in models.items():
        for model_type, model_list in model_dict.items():
            for model in model_list:
                display_name = f"{provider_name.title()} - {model.name}"
                options.append({'label': display_name, 'value': model.name})
    
    return options
```

### Agent Integration

**Creating Agents with Providers:**
```python
from tradingagents.agents.base import BaseAgent
from tradingagents.providers.registry import ProviderRegistry

# Create agent with specific provider
registry = ProviderRegistry()
provider = registry.get_provider("chutes")

agent = BaseAgent(
    provider=provider,
    model="aa5ff190-f995-5edf-9331-ea8fc5734f3e",
    agent_type="analyst"
)

# Use agent
response = agent.analyze("Analyze market trends for AAPL")
```

**Provider Switching:**
```python
# Switch providers at runtime
current_provider = agent.provider
new_provider = registry.get_provider("openai")
agent.switch_provider(new_provider, "gpt-4")
```

## Best Practices

### 1. Error Handling

Always handle provider-specific errors gracefully:

```python
try:
    response = provider.invoke(model, prompt)
except LLMProviderAPIError as e:
    logger.error(f"API error: {e}")
    # Fallback to alternative provider
    fallback_provider = registry.get_provider("openai")
    response = fallback_provider.invoke("gpt-3.5-turbo", prompt)
except LLMProviderConfigError as e:
    logger.error(f"Configuration error: {e}")
    # Handle configuration issues
```

### 2. Performance Optimization

**Provider Caching:**
```python
# Provider instances are cached automatically
registry = ProviderRegistry()
provider = registry.get_provider("chutes")  # Cached after first call
```

**Model Caching:**
```python
# Model lists are cached to reduce API calls
models = provider.get_models()  # Cached for 5 minutes
```

### 3. Configuration Management

**Use Environment Variables:**
```python
import os
from dotenv import load_dotenv

load_dotenv()  # Load from .env file

config = {
    'api_key': os.getenv('CHUTES_API_KEY'),
    'timeout': int(os.getenv('CHUTES_TIMEOUT', '30'))
}
```

**Validate Configuration:**
```python
def validate_provider_config(provider_name: str) -> bool:
    registry = ProviderRegistry()
    try:
        provider = registry.get_provider(provider_name)
        return provider.test_connection()
    except Exception as e:
        logger.error(f"Provider {provider_name} validation failed: {e}")
        return False
```

### 4. Testing

**Mock Providers for Testing:**
```python
from unittest.mock import Mock, patch

class MockProvider(LLMProvider):
    def get_models(self):
        return {
            "quick_think": [LLMModel("test-model", "mock", "quick_think")],
            "deep_think": [LLMModel("test-model-deep", "mock", "deep_think")]
        }
    
    def invoke(self, model, prompt, **kwargs):
        return LLMResponse("Mock response", model, "mock")

# Use in tests
with patch('tradingagents.providers.registry.ProviderRegistry.get_provider') as mock_get:
    mock_get.return_value = MockProvider({})
    # Test your code
```

## Troubleshooting

### Common Issues

#### 1. API Key Not Found

**Error:** `CHUTES_API_KEY not found in configuration`

**Solution:**
```bash
# Set environment variable
export CHUTES_API_KEY="your-api-key"

# Or add to .env file
echo "CHUTES_API_KEY=your-api-key" >> .env
```

#### 2. Invalid UUID Format

**Error:** `Invalid model UUID format`

**Solution:**
```python
import re

def validate_uuid(uuid_string: str) -> bool:
    pattern = r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
    return bool(re.match(pattern, uuid_string.lower()))
```

#### 3. Connection Timeout

**Error:** `Request timeout after 30 seconds`

**Solution:**
```yaml
providers:
  chutes:
    timeout: 60  # Increase timeout
```

#### 4. Provider Not Registered

**Error:** `Provider 'custom' not found in registry`

**Solution:**
```python
from tradingagents.providers.registry import ProviderRegistry

registry = ProviderRegistry()
registry.register_provider("custom", CustomProvider)
```

### Debug Mode

Enable debug logging for troubleshooting:

```python
import logging

# Enable debug logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger("tradingagents.providers")
```

### Health Checks

Implement health checks for monitoring:

```python
def check_provider_health(provider_name: str) -> Dict[str, Any]:
    registry = ProviderRegistry()
    
    try:
        provider = registry.get_provider(provider_name)
        is_healthy = provider.test_connection()
        models = provider.get_models()
        
        return {
            "provider": provider_name,
            "healthy": is_healthy,
            "model_count": sum(len(m) for m in models.values()),
            "last_check": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "provider": provider_name,
            "healthy": False,
            "error": str(e),
            "last_check": datetime.now().isoformat()
        }
```

## Performance Optimization

### 1. Provider Caching

The system automatically caches provider instances:

```python
# First call creates instance
provider1 = registry.get_provider("chutes")

# Subsequent calls return cached instance
provider2 = registry.get_provider("chutes")  # Same object

assert provider1 is provider2  # True
```

### 2. Model Caching

Model lists are cached to reduce API calls:

```python
# Models are cached for 5 minutes
models = provider.get_models()  # API call
models = provider.get_models()  # From cache
```

### 3. Connection Pooling

For high-throughput applications:

```python
import aiohttp
import asyncio

class AsyncProvider(LLMProvider):
    def __init__(self, config):
        super().__init__(config)
        self.session = aiohttp.ClientSession()
    
    async def async_invoke(self, model: str, prompt: str) -> LLMResponse:
        # Async implementation
        pass
```

### 4. Batch Processing

For multiple requests:

```python
def batch_invoke(provider, model, prompts):
    """Process multiple prompts efficiently"""
    responses = []
    for prompt in prompts:
        response = provider.invoke(model, prompt)
        responses.append(response)
    return responses
```

### 5. Memory Management

Monitor memory usage:

```python
import psutil
import os

def monitor_memory_usage():
    process = psutil.Process(os.getpid())
    memory_info = process.memory_info()
    
    return {
        "rss": memory_info.rss / 1024 / 1024,  # MB
        "vms": memory_info.vms / 1024 / 1024   # MB
    }
```

## Conclusion

The provider system offers a flexible, extensible architecture for integrating multiple LLM providers. By following this implementation guide, you can effectively use, extend, and optimize the provider system for your specific needs.

For additional support:
- Check the [API Documentation](api-documentation.md)
- Review the [Migration Guide](migration-guide.md)
- Consult the [Troubleshooting FAQ](troubleshooting-faq.md)