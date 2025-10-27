# Community Contribution Guide

## Overview

This guide helps community members contribute new LLM providers to the Trading Agents system. The provider architecture is designed to be extensible, allowing anyone to add support for new LLM services.

## Table of Contents

1. [Contribution Overview](#contribution-overview)
2. [Provider Development Tutorial](#provider-development-tutorial)
3. [Code Contribution Guidelines](#code-contribution-guidelines)
4. [Testing Requirements](#testing-requirements)
5. [Documentation Requirements](#documentation-requirements)
6. [Review Process](#review-process)
7. [Provider Examples](#provider-examples)
8. [Common Patterns](#common-patterns)
9. [Troubleshooting Contributions](#troubleshooting-contributions)

## Contribution Overview

### Why Contribute?

- **Expand Provider Ecosystem**: Add support for new LLM services
- **Community Recognition**: Showcase your development skills
- **Real-World Impact**: Help users access diverse AI models
- **Learning Opportunity**: Understand provider architecture patterns

### Types of Contributions

1. **New Provider Implementation**: Add support for a new LLM service
2. **Provider Enhancements**: Improve existing providers
3. **Bug Fixes**: Resolve issues in current providers
4. **Documentation**: Improve guides and examples
5. **Testing**: Add test coverage for providers

### Contribution Process

```mermaid
graph TD
    A[Fork Repository] --> B[Create Provider]
    B --> C[Write Tests]
    C --> D[Add Documentation]
    D --> E[Submit PR]
    E --> F[Code Review]
    F --> G[Automated Testing]
    G --> H[Merge]
    H --> I[Release]
```

## Provider Development Tutorial

### Step 1: Understand the Provider Interface

All providers must implement the `LLMProvider` abstract base class:

```python
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from tradingagents.providers.base import LLMProvider, LLMModel, LLMResponse

class CustomProvider(LLMProvider):
    """Custom LLM provider implementation."""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        # Initialize provider-specific resources
        self.client = None  # Your API client
        self.base_url = config.get('base_url', 'https://api.example.com/v1')
    
    @abstractmethod
    def _validate_config(self) -> None:
        """Validate provider-specific configuration."""
        pass
    
    @abstractmethod
    def get_models(self) -> Dict[str, List[LLMModel]]:
        """Get available models for this provider."""
        pass
    
    @abstractmethod
    def invoke(self, model: str, prompt: str, **kwargs) -> LLMResponse:
        """Invoke the LLM with given prompt and model."""
        pass
    
    @abstractmethod
    def get_embedding(self, text: str, model: Optional[str] = None) -> List[float]:
        """Get embedding for the given text."""
        pass
```

### Step 2: Create Provider Skeleton

Create a new file for your provider:

```python
# tradingagents/providers/custom_provider.py
import time
import httpx
from typing import Dict, Any, List, Optional
from tradingagents.providers.base import (
    LLMProvider, LLMModel, LLMResponse, 
    LLMProviderConfigError, LLMProviderAPIError
)

class CustomProvider(LLMProvider):
    """Custom LLM provider implementation."""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.api_key = config.get('api_key')
        self.base_url = config.get('base_url', 'https://api.custom.com/v1')
        self.timeout = config.get('timeout', 30)
        
        # Initialize HTTP client
        self.client = httpx.Client(
            base_url=self.base_url,
            headers={'Authorization': f'Bearer {self.api_key}'},
            timeout=self.timeout
        )
    
    def _validate_config(self) -> None:
        """Validate Custom provider configuration."""
        if not self.api_key:
            raise LLMProviderConfigError("CUSTOM_API_KEY is required")
        
        if not self.api_key.startswith('custom_'):
            raise LLMProviderConfigError("Invalid Custom API key format")
    
    def get_models(self) -> Dict[str, List[LLMModel]]:
        """Get available Custom models."""
        # Option 1: Hardcoded models
        return {
            "quick_think": [
                LLMModel(
                    name="custom-fast",
                    provider="custom",
                    model_type="quick_think",
                    description="Fast model for simple tasks",
                    max_tokens=2048,
                    cost_per_1k_tokens=0.001
                ),
                LLMModel(
                    name="custom-balanced",
                    provider="custom",
                    model_type="quick_think",
                    description="Balanced model for general tasks",
                    max_tokens=4096,
                    cost_per_1k_tokens=0.002
                )
            ],
            "deep_think": [
                LLMModel(
                    name="custom-powerful",
                    provider="custom",
                    model_type="deep_think",
                    description="Powerful model for complex tasks",
                    max_tokens=8192,
                    cost_per_1k_tokens=0.005
                )
            ]
        }
        
        # Option 2: Auto-discovery from API
        # try:
        #     response = self.client.get("/models")
        #     models_data = response.json()
        #     return self._parse_models_response(models_data)
        # except Exception as e:
        #     raise LLMProviderAPIError(f"Failed to fetch models: {e}")
    
    def invoke(self, model: str, prompt: str, **kwargs) -> LLMResponse:
        """Invoke Custom LLM with given prompt and model."""
        start_time = time.time()
        
        try:
            # Prepare request payload
            payload = {
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": kwargs.get("max_tokens", 1024),
                "temperature": kwargs.get("temperature", 0.7),
                **{k: v for k, v in kwargs.items() 
                   if k not in ["max_tokens", "temperature"]}
            }
            
            # Make API request
            response = self.client.post("/chat/completions", json=payload)
            response.raise_for_status()
            
            data = response.json()
            response_time = time.time() - start_time
            
            # Parse response
            return LLMResponse(
                content=data['choices'][0]['message']['content'],
                model=model,
                provider="custom",
                usage=data.get('usage'),
                response_time=response_time
            )
            
        except httpx.HTTPStatusError as e:
            error_msg = f"Custom API error: {e.response.text}"
            raise LLMProviderAPIError(error_msg)
        except Exception as e:
            raise LLMProviderAPIError(f"Custom provider error: {e}")
    
    def get_embedding(self, text: str, model: Optional[str] = None) -> List[float]:
        """Get embedding for the given text."""
        if not self.supports_embeddings():
            raise LLMProviderAPIError("Custom provider does not support embeddings")
        
        try:
            embedding_model = model or "custom-embedding-v1"
            
            response = self.client.post("/embeddings", json={
                "model": embedding_model,
                "input": text
            })
            response.raise_for_status()
            
            data = response.json()
            return data['data'][0]['embedding']
            
        except httpx.HTTPStatusError as e:
            raise LLMProviderAPIError(f"Embedding API error: {e.response.text}")
        except Exception as e:
            raise LLMProviderAPIError(f"Embedding generation error: {e}")
    
    def supports_streaming(self) -> bool:
        """Check if provider supports streaming responses."""
        return True  # If your provider supports streaming
    
    def supports_embeddings(self) -> bool:
        """Check if provider supports embeddings."""
        return True  # If your provider supports embeddings
    
    def test_connection(self) -> bool:
        """Test connection to Custom provider."""
        try:
            response = self.client.get("/health")
            return response.status_code == 200
        except Exception:
            return False
```

### Step 3: Register Your Provider

Add your provider to the registry:

```python
# tradingagents/providers/registry.py
from .custom_provider import CustomProvider

class ProviderRegistry:
    def __init__(self):
        self._providers = {
            "openai": OpenAIProvider,
            "chutes": ChutesProvider,
            "custom": CustomProvider,  # Add your provider
        }
        self._instances = {}
```

Update the `__init__.py` file:

```python
# tradingagents/providers/__init__.py
from .base import LLMProvider, LLMModel, LLMResponse
from .openai_provider import OpenAIProvider
from .chutes_provider import ChutesProvider
from .custom_provider import CustomProvider  # Add import
from .registry import ProviderRegistry

__all__ = [
    'LLMProvider', 'LLMModel', 'LLMResponse',
    'OpenAIProvider', 'ChutesProvider', 'CustomProvider',  # Add to exports
    'ProviderRegistry'
]
```

### Step 4: Add Configuration Support

Update configuration handling:

```yaml
# config/llm_providers.yaml
providers:
  openai:
    api_key: ${OPENAI_API_KEY}
  chutes:
    api_key: ${CHUTES_API_KEY}
  custom:  # Add your provider
    api_key: ${CUSTOM_API_KEY}
    base_url: ${CUSTOM_BASE_URL:-https://api.custom.com/v1}
    timeout: ${CUSTOM_TIMEOUT:-30}

default_provider: "openai"
fallback_provider: "openai"
```

## Code Contribution Guidelines

### 1. Code Style

Follow the existing code style and conventions:

```python
# Use type hints
def invoke(self, model: str, prompt: str, **kwargs) -> LLMResponse:
    pass

# Use docstrings
def get_models(self) -> Dict[str, List[LLMModel]]:
    """
    Get available models for this provider.
    
    Returns:
        Dictionary with keys "quick_think" and "deep_think" containing
        lists of LLMModel objects
    """
    pass

# Follow naming conventions
class CustomProvider(LLMProvider):  # PascalCase for classes
    def __init__(self, config: Dict[str, Any]):  # snake_case for methods
        self.api_key = config.get('api_key')  # snake_case for variables
```

### 2. Error Handling

Implement comprehensive error handling:

```python
def invoke(self, model: str, prompt: str, **kwargs) -> LLMResponse:
    try:
        # API call logic
        response = self.client.post("/chat/completions", json=payload)
        response.raise_for_status()
        return self._parse_response(response.json())
        
    except httpx.HTTPStatusError as e:
        # Handle HTTP errors with specific messages
        if e.response.status_code == 401:
            raise LLMProviderAPIError("Authentication failed: Invalid API key")
        elif e.response.status_code == 429:
            raise LLMProviderAPIError("Rate limit exceeded: Please wait before retrying")
        elif e.response.status_code == 404:
            raise LLMProviderAPIError(f"Model '{model}' not found")
        else:
            raise LLMProviderAPIError(f"API error: {e.response.text}")
    
    except httpx.TimeoutException:
        raise LLMProviderAPIError("Request timeout: Please try again")
    
    except Exception as e:
        raise LLMProviderAPIError(f"Unexpected error: {e}")
```

### 3. Configuration Validation

Validate all configuration parameters:

```python
def _validate_config(self) -> None:
    """Validate provider-specific configuration."""
    required_fields = ['api_key']
    
    for field in required_fields:
        if not self.config.get(field):
            raise LLMProviderConfigError(f"{field.upper()} is required")
    
    # Validate API key format
    api_key = self.config['api_key']
    if not api_key.startswith('custom_'):
        raise LLMProviderConfigError("Invalid API key format")
    
    # Validate optional fields
    if 'timeout' in self.config:
        timeout = self.config['timeout']
        if not isinstance(timeout, int) or timeout <= 0:
            raise LLMProviderConfigError("Timeout must be a positive integer")
    
    # Validate URL format
    base_url = self.config.get('base_url', '')
    if base_url and not base_url.startswith('https://'):
        raise LLMProviderConfigError("Base URL must use HTTPS")
```

### 4. Logging

Add appropriate logging for debugging:

```python
import logging

logger = logging.getLogger(__name__)

class CustomProvider(LLMProvider):
    def invoke(self, model: str, prompt: str, **kwargs) -> LLMResponse:
        logger.debug(f"Invoking {model} with prompt length: {len(prompt)}")
        
        try:
            response = self._make_api_request(model, prompt, **kwargs)
            logger.info(f"Successfully generated response with {len(response.content)} characters")
            return response
        except Exception as e:
            logger.error(f"API request failed: {e}")
            raise
```

## Testing Requirements

### 1. Unit Tests

Create comprehensive unit tests for your provider:

```python
# tests/unit/test_custom_provider.py
import pytest
from unittest.mock import Mock, patch
from tradingagents.providers.custom_provider import CustomProvider
from tradingagents.providers.base import LLMProviderConfigError, LLMProviderAPIError

class TestCustomProvider:
    def test_init_with_valid_config(self):
        """Test provider initialization with valid config."""
        config = {
            'api_key': 'custom_test_key_123',
            'base_url': 'https://api.test.com/v1',
            'timeout': 30
        }
        
        provider = CustomProvider(config)
        assert provider.api_key == 'custom_test_key_123'
        assert provider.base_url == 'https://api.test.com/v1'
        assert provider.timeout == 30
    
    def test_init_with_missing_api_key(self):
        """Test initialization fails without API key."""
        config = {}
        
        with pytest.raises(LLMProviderConfigError, match="CUSTOM_API_KEY is required"):
            CustomProvider(config)
    
    def test_get_models(self):
        """Test model listing."""
        provider = CustomProvider({'api_key': 'custom_test_key'})
        models = provider.get_models()
        
        assert 'quick_think' in models
        assert 'deep_think' in models
        assert len(models['quick_think']) >= 1
        assert len(models['deep_think']) >= 1
    
    @patch('httpx.Client.post')
    def test_invoke_success(self, mock_post):
        """Test successful API invocation."""
        # Mock API response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'choices': [{'message': {'content': 'Test response'}}],
            'usage': {'prompt_tokens': 10, 'completion_tokens': 5}
        }
        mock_post.return_value = mock_response
        
        provider = CustomProvider({'api_key': 'custom_test_key'})
        response = provider.invoke('custom-fast', 'Test prompt')
        
        assert response.content == 'Test response'
        assert response.model == 'custom-fast'
        assert response.provider == 'custom'
        assert response.usage['prompt_tokens'] == 10
    
    @patch('httpx.Client.post')
    def test_invoke_api_error(self, mock_post):
        """Test API error handling."""
        mock_response = Mock()
        mock_response.status_code = 401
        mock_response.text = 'Unauthorized'
        mock_post.return_value.raise_for_status.side_effect = \
            httpx.HTTPStatusError("401 Unauthorized", request=Mock(), response=mock_response)
        
        provider = CustomProvider({'api_key': 'invalid_key'})
        
        with pytest.raises(LLMProviderAPIError, match="Authentication failed"):
            provider.invoke('custom-fast', 'Test prompt')
    
    def test_supports_embeddings(self):
        """Test embedding support indication."""
        provider = CustomProvider({'api_key': 'custom_test_key'})
        assert provider.supports_embeddings() is True
    
    def test_test_connection_success(self):
        """Test successful connection test."""
        with patch('httpx.Client.get') as mock_get:
            mock_response = Mock()
            mock_response.status_code = 200
            mock_get.return_value = mock_response
            
            provider = CustomProvider({'api_key': 'custom_test_key'})
            assert provider.test_connection() is True
    
    def test_test_connection_failure(self):
        """Test failed connection test."""
        with patch('httpx.Client.get', side_effect=Exception("Network error")):
            provider = CustomProvider({'api_key': 'custom_test_key'})
            assert provider.test_connection() is False
```

### 2. Integration Tests

Add integration tests for the complete workflow:

```python
# tests/integration/test_custom_integration.py
import pytest
from tradingagents.providers.registry import ProviderRegistry

class TestCustomIntegration:
    def test_provider_registration(self):
        """Test provider is properly registered."""
        registry = ProviderRegistry()
        providers = registry.list_providers()
        
        assert 'custom' in providers
    
    def test_provider_instance_creation(self):
        """Test provider instance creation."""
        registry = ProviderRegistry()
        provider = registry.get_provider('custom')
        
        assert provider is not None
        assert provider.__class__.__name__ == 'CustomProvider'
    
    def test_end_to_end_invocation(self):
        """Test complete end-to-end invocation."""
        pytest.skip("Requires real API key - run manually")
        
        # This test would be run manually with real credentials
        registry = ProviderRegistry()
        provider = registry.get_provider('custom')
        
        response = provider.invoke('custom-fast', 'Hello, world!')
        assert response.content is not None
        assert len(response.content) > 0
```

### 3. Performance Tests

Add performance benchmarks:

```python
# tests/performance/test_custom_performance.py
import time
import pytest
from tradingagents.providers.custom_provider import CustomProvider

class TestCustomPerformance:
    def test_response_time_within_limits(self):
        """Test response times are within acceptable limits."""
        provider = CustomProvider({
            'api_key': 'test_key',
            'base_url': 'https://httpbin.org/post'  # Mock endpoint
        })
        
        start_time = time.time()
        try:
            response = provider.invoke('custom-fast', 'Test prompt')
            response_time = time.time() - start_time
            
            # Should respond within 30 seconds
            assert response_time < 30.0
        except Exception:
            # Even failed requests should timeout quickly
            response_time = time.time() - start_time
            assert response_time < 35.0  # Allow some buffer for timeout
    
    def test_concurrent_requests(self):
        """Test handling of concurrent requests."""
        import threading
        import queue
        
        provider = CustomProvider({'api_key': 'test_key'})
        results = queue.Queue()
        
        def make_request():
            try:
                response = provider.invoke('custom-fast', 'Test prompt')
                results.put(('success', response))
            except Exception as e:
                results.put(('error', e))
        
        # Launch 5 concurrent requests
        threads = []
        for _ in range(5):
            thread = threading.Thread(target=make_request)
            threads.append(thread)
            thread.start()
        
        # Wait for completion
        for thread in threads:
            thread.join(timeout=60)
        
        # Check results
        success_count = 0
        error_count = 0
        
        while not results.empty():
            status, result = results.get()
            if status == 'success':
                success_count += 1
            else:
                error_count += 1
        
        # At least some requests should succeed
        assert success_count + error_count == 5
```

### 4. Test Configuration

Add test configuration to `pytest.ini`:

```ini
[tool:pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = 
    -v
    --tb=short
    --strict-markers
    --disable-warnings
markers =
    unit: Unit tests
    integration: Integration tests
    performance: Performance tests
    slow: Slow running tests
```

## Documentation Requirements

### 1. Provider Documentation

Create comprehensive documentation for your provider:

```markdown
# Custom Provider Documentation

## Overview

The Custom provider integrates with Custom AI's API to provide access to their language models.

## Configuration

### Required Parameters

| Parameter | Environment Variable | Description |
|-----------|-------------------|-------------|
| `api_key` | `CUSTOM_API_KEY` | Custom AI API key |

### Optional Parameters

| Parameter | Environment Variable | Default | Description |
|-----------|-------------------|---------|-------------|
| `base_url` | `CUSTOM_BASE_URL` | `https://api.custom.com/v1` | API base URL |
| `timeout` | `CUSTOM_TIMEOUT` | `30` | Request timeout (seconds) |

### Example Configuration

```yaml
providers:
  custom:
    api_key: ${CUSTOM_API_KEY}
    base_url: ${CUSTOM_BASE_URL:-https://api.custom.com/v1}
    timeout: ${CUSTOM_TIMEOUT:-30}
```

## Supported Models

### Quick Think Models

| Model | Max Tokens | Cost/1k Tokens |
|--------|-------------|------------------|
| `custom-fast` | 2048 | $0.001 |
| `custom-balanced` | 4096 | $0.002 |

### Deep Think Models

| Model | Max Tokens | Cost/1k Tokens |
|--------|-------------|------------------|
| `custom-powerful` | 8192 | $0.005 |

## Usage Examples

### CLI Usage

```bash
# Set environment variables
export CUSTOM_API_KEY="your-custom-api-key"

# Use Custom provider
python cli/main.py --provider custom --model custom-fast --prompt "Hello, world!"
```

### Python Usage

```python
from tradingagents.providers.registry import ProviderRegistry

registry = ProviderRegistry()
provider = registry.get_provider('custom')

response = provider.invoke('custom-fast', 'Analyze this text')
print(response.content)
```

## Limitations

- Embeddings are supported but limited to 2048 tokens
- Streaming is supported
- Rate limits: 100 requests per minute
- Maximum concurrent requests: 5

## Troubleshooting

### Common Issues

1. **Authentication Failed**: Check API key format
2. **Rate Limited**: Implement backoff strategy
3. **Model Not Found**: Verify model name spelling

For more help, see the [Troubleshooting Guide](troubleshooting-faq.md).
```

### 2. API Documentation

Update the main API documentation:

```markdown
# API Documentation

## Custom Provider

### Class: CustomProvider

```python
class CustomProvider(LLMProvider):
    """Custom AI provider implementation."""
```

#### Methods

##### invoke(model, prompt, **kwargs)

Invoke Custom AI model with given prompt.

**Parameters:**
- `model` (str): Model name (e.g., "custom-fast")
- `prompt` (str): Input prompt
- `**kwargs`: Additional parameters (temperature, max_tokens, etc.)

**Returns:**
- `LLMResponse`: Response object with content and metadata

**Example:**
```python
provider = CustomProvider({'api_key': 'your-key'})
response = provider.invoke('custom-fast', 'Hello, world!', temperature=0.7)
print(response.content)
```
```

### 3. Update Main Documentation

Update the main documentation files:

```markdown
# Provider Implementation Guide

## Available Providers

### OpenAI Provider
- **Models**: GPT-3.5-turbo, GPT-4, GPT-4-turbo
- **Embeddings**: Supported
- **Streaming**: Supported

### Chutes.ai Provider
- **Models**: UUID-based models
- **Embeddings**: Not supported
- **Streaming**: Not supported

### Custom Provider
- **Models**: custom-fast, custom-balanced, custom-powerful
- **Embeddings**: Supported
- **Streaming**: Supported
```

## Review Process

### 1. Pull Request Requirements

Before submitting a PR, ensure:

- [ ] All tests pass (`pytest tests/`)
- [ ] Code coverage >80% for new code
- [ ] Documentation is updated
- [ ] Code follows style guidelines
- [ ] No breaking changes to existing APIs
- [ ] Security review passed

### 2. PR Template

Use this template for your pull request:

```markdown
## Description

Brief description of your changes.

## Type of Change

- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Provider Details

**Provider Name**: Custom Provider
**Provider Class**: CustomProvider
**API Documentation**: https://docs.custom.com/api

## Testing

- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Manual testing completed
- [ ] Performance tests pass

## Checklist

- [ ] Code follows project style guidelines
- [ ] Self-review of the code completed
- [ ] Documentation updated
- [ ] Added tests for new functionality
- [ ] All tests passing
```

### 3. Review Criteria

Your contribution will be reviewed based on:

1. **Code Quality**
   - Clean, readable code
   - Proper error handling
   - Type hints and docstrings

2. **Test Coverage**
   - Comprehensive unit tests
   - Integration tests
   - Edge case handling

3. **Documentation**
   - Complete API documentation
   - Usage examples
   - Configuration guide

4. **Security**
   - No hardcoded secrets
   - Proper input validation
   - Secure API key handling

5. **Performance**
   - Reasonable response times
   - Efficient resource usage
   - Proper error handling

## Provider Examples

### Example 1: Simple HTTP Provider

```python
class SimpleHTTPProvider(LLMProvider):
    """Simple HTTP-based LLM provider."""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.client = httpx.Client(
            base_url=config['base_url'],
            headers={'Authorization': f"Bearer {config['api_key']}"}
        )
    
    def invoke(self, model: str, prompt: str, **kwargs) -> LLMResponse:
        response = self.client.post("/generate", json={
            "model": model,
            "prompt": prompt,
            **kwargs
        })
        
        return LLMResponse(
            content=response.json()['text'],
            model=model,
            provider=self.get_provider_name()
        )
```

### Example 2: Async Provider

```python
import asyncio
import aiohttp

class AsyncProvider(LLMProvider):
    """Async LLM provider implementation."""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.session = None
    
    async def _ensure_session(self):
        if self.session is None:
            self.session = aiohttp.ClientSession(
                headers={'Authorization': f"Bearer {self.config['api_key']}"}
            )
    
    async def ainvoke(self, model: str, prompt: str, **kwargs) -> LLMResponse:
        await self._ensure_session()
        
        async with self.session.post("/generate", json={
            "model": model,
            "prompt": prompt,
            **kwargs
        }) as response:
            data = await response.json()
            
            return LLMResponse(
                content=data['text'],
                model=model,
                provider=self.get_provider_name()
            )
    
    def invoke(self, model: str, prompt: str, **kwargs) -> LLMResponse:
        """Sync wrapper for async method."""
        return asyncio.run(self.ainvoke(model, prompt, **kwargs))
```

### Example 3: Mock Provider for Testing

```python
class MockProvider(LLMProvider):
    """Mock provider for testing."""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.responses = config.get('responses', {})
        self.delay = config.get('delay', 0.1)
    
    def invoke(self, model: str, prompt: str, **kwargs) -> LLMResponse:
        # Simulate network delay
        time.sleep(self.delay)
        
        # Return predefined response or default
        response_text = self.responses.get(prompt, f"Mock response for: {prompt}")
        
        return LLMResponse(
            content=response_text,
            model=model,
            provider="mock"
        )
    
    def get_models(self) -> Dict[str, List[LLMModel]]:
        return {
            "quick_think": [LLMModel("mock-fast", "mock", "quick_think")],
            "deep_think": [LLMModel("mock-deep", "mock", "deep_think")]
        }
```

## Common Patterns

### 1. Configuration Pattern

```python
def _get_config_value(self, key: str, default: Any = None) -> Any:
    """Get configuration value with environment variable fallback."""
    # Check config first
    if key in self.config:
        return self.config[key]
    
    # Check environment variable
    env_var = f"{self.get_provider_name().upper()}_{key.upper()}"
    return os.getenv(env_var, default)
```

### 2. Error Handling Pattern

```python
def _handle_api_error(self, error: Exception) -> None:
    """Handle API errors with appropriate exceptions."""
    if isinstance(error, httpx.HTTPStatusError):
        status_code = error.response.status_code
        
        if status_code == 401:
            raise LLMProviderAPIError("Authentication failed")
        elif status_code == 429:
            raise LLMProviderAPIError("Rate limit exceeded")
        elif status_code == 404:
            raise LLMProviderAPIError("Resource not found")
        else:
            raise LLMProviderAPIError(f"API error: {error.response.text}")
    else:
        raise LLMProviderAPIError(f"Unexpected error: {error}")
```

### 3. Retry Pattern

```python
import time
from typing import Callable, Any

def _retry_with_backoff(
    self, 
    func: Callable, 
    max_retries: int = 3, 
    base_delay: float = 1.0
) -> Any:
    """Retry function with exponential backoff."""
    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            
            delay = base_delay * (2 ** attempt)
            time.sleep(delay)
```

### 4. Caching Pattern

```python
from functools import lru_cache
import hashlib

def _cache_key(self, model: str, prompt: str, **kwargs) -> str:
    """Generate cache key for request."""
    key_data = f"{model}:{prompt}:{sorted(kwargs.items())}"
    return hashlib.md5(key_data.encode()).hexdigest()

@lru_cache(maxsize=100)
def _cached_invoke(self, model: str, prompt: str, **kwargs) -> LLMResponse:
    """Cached version of invoke method."""
    return self._actual_invoke(model, prompt, **kwargs)
```

## Troubleshooting Contributions

### Common Issues

1. **Import Errors**
   ```python
   # Wrong
   from tradingagents.providers.custom_provider import CustomProvider
   
   # Right
   from tradingagents.providers.custom_provider import CustomProvider
   ```

2. **Registration Issues**
   ```python
   # Don't forget to register in __init__.py
   from .custom_provider import CustomProvider
   ```

3. **Test Failures**
   - Mock external API calls
   - Use proper assertions
   - Test error conditions

4. **Documentation Issues**
   - Update all relevant files
   - Include examples
   - Test your examples

### Debugging Tips

1. **Enable Debug Logging**
   ```python
   import logging
   logging.basicConfig(level=logging.DEBUG)
   ```

2. **Use Mock Providers**
   ```python
   # Create mock provider for testing
   mock_provider = MockProvider({'delay': 0})
   ```

3. **Test Configuration**
   ```python
   # Validate configuration early
   provider = CustomProvider(config)
   provider._validate_config()  # Will raise if invalid
   ```

## Getting Help

### Community Resources

1. **GitHub Issues**: Report bugs and request features
2. **Discord/Slack**: Real-time discussion
3. **Documentation**: Always up-to-date guides
4. **Examples**: Real-world implementation examples

### Contact Information

- **Maintainers**: List in repository README
- **Code Reviewers**: Active community members
- **Support Channels**: Community forums

## Conclusion

Contributing to the Trading Agents provider ecosystem helps everyone access diverse AI capabilities. Follow this guide to ensure your contribution is high-quality, well-tested, and properly documented.

Key takeaways:
1. **Implement the full interface** - All abstract methods must be implemented
2. **Write comprehensive tests** - Unit, integration, and performance tests
3. **Document thoroughly** - API docs, configuration, and examples
4. **Follow patterns** - Use established patterns for consistency
5. **Engage with community** - Participate in reviews and discussions

Thank you for contributing to the Trading Agents project! 🚀