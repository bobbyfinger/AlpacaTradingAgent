# Agent Migration Guide

This document provides comprehensive guidance for migrating existing agents to use the new LLM provider abstraction layer.

## Overview

The AlpacaTradingAgent system has been enhanced with a provider abstraction layer that supports multiple LLM providers (OpenAI, Chutes.ai, etc.). This guide helps you migrate existing agents to use this new system while maintaining backward compatibility.

## Migration Benefits

- **Multi-Provider Support**: Easy switching between OpenAI, Chutes.ai, and future providers
- **Unified Configuration**: Centralized provider management and configuration
- **Performance Monitoring**: Built-in metrics tracking for cost and usage
- **Fallback Support**: Automatic fallback to alternative providers on failures
- **Future-Proof**: Easy addition of new providers without code changes

## Migration Strategy

### Phase 1: Immediate Compatibility (No Code Changes)

Existing agents will continue to work without changes through the legacy wrapper system:

```python
# Existing code continues to work
import openai
response = openai.ChatCompletion.create(...)  # Still works
```

### Phase 2: Basic Migration (Minimal Changes)

Update agents to use the new BaseAgent class:

```python
# Before
import openai
from tradingagents.dataflows.config import get_openai_api_key

class MyAgent:
    def __init__(self):
        self.client = openai.OpenAI(api_key=get_openai_api_key())
    
    def analyze(self, prompt):
        response = self.client.chat.completions.create(...)
        return response.choices[0].message.content

# After
from tradingagents.agents.utils.agent_base import BaseAgent

class MyAgent(BaseAgent):
    def __init__(self, config=None):
        super().__init__(config or {"agent_type": "quick_think"})
    
    def analyze(self, prompt):
        return self.invoke_llm(prompt)
```

### Phase 3: Full Migration (Enhanced Features)

Leverage all features of the new system:

```python
from tradingagents.agents.utils.agent_base import BaseAgent
from tradingagents.dataflows.llm_config import get_llm_config

class MyAgent(BaseAgent):
    def __init__(self, config=None):
        super().__init__(config or {"agent_type": "quick_think"})
        
        # Access advanced features
        self.llm_config = get_llm_config()
        self.performance_metrics = {}
    
    def analyze_with_fallback(self, prompt):
        try:
            return self.invoke_llm(prompt)
        except Exception as e:
            # Switch to fallback provider
            self.switch_provider("openai")
            return self.invoke_llm(prompt)
    
    def get_performance_report(self):
        return self.get_performance_metrics()
```

## Step-by-Step Migration

### Step 1: Update Imports

Replace direct OpenAI imports:

```python
# Remove
import openai
from tradingagents.dataflows.config import get_openai_api_key

# Add
from tradingagents.agents.utils.agent_base import BaseAgent
from tradingagents.dataflows.llm_config import get_llm_config
```

### Step 2: Update Class Definition

Change base class:

```python
# Before
class TraderAgent:
    def __init__(self):
        self.client = openai.OpenAI(api_key=get_openai_api_key())

# After
class TraderAgent(BaseAgent):
    def __init__(self, config=None):
        super().__init__(config or {"agent_type": "trader"})
```

### Step 3: Update LLM Calls

Replace direct OpenAI calls:

```python
# Before
response = self.client.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": prompt}]
)
return response.choices[0].message.content

# After
return self.invoke_llm(prompt)
```

### Step 4: Update Configuration

Update agent configuration to use new system:

```python
# Agent configuration
config = {
    "agent_type": "trader",  # or "analyst", "risk_manager"
    "provider": "openai",     # optional, uses default
    "model": "gpt-4",        # optional, uses default for type
    "temperature": 0.7,        # optional
    "max_tokens": 2048,        # optional
}

agent = TraderAgent(config)
```

## Configuration Examples

### Basic Configuration

```python
# Use defaults
agent = BaseAgent()

# Specify provider
agent = BaseAgent({"provider": "chutes"})

# Specify model
agent = BaseAgent({"model": "chutes-pro"})

# Full configuration
config = {
    "provider": "openai",
    "model": "gpt-4o-mini",
    "temperature": 0.7,
    "max_tokens": 1500,
    "agent_type": "quick_think"
}
agent = BaseAgent(config)
```

### Advanced Configuration

```python
from tradingagents.dataflows.llm_config import get_llm_config

# Get global configuration
llm_config = get_llm_config()

# Set default models
llm_config.set_default_model("quick_think", "chutes-fast")
llm_config.set_default_model("deep_think", "chutes-ultra")

# Add new provider configuration
llm_config.add_provider_config("custom_provider", {
    "api_key": "your-api-key",
    "base_url": "https://api.custom.com"
})
```

## Agent Type Guidelines

### Quick Think Agents

For agents that need fast responses:

```python
config = {
    "agent_type": "quick_think",
    "model": "openai:gpt-4o-mini",  # or "chutes-fast"
    "temperature": 0.3,  # Lower for consistency
    "max_tokens": 1000   # Shorter responses
}
```

### Deep Think Agents

For agents that need detailed analysis:

```python
config = {
    "agent_type": "deep_think",
    "model": "openai:o3-mini",  # or "chutes-ultra"
    "temperature": 0.8,  # Higher for creativity
    "max_tokens": 4000   # Longer responses
}
```

### Analyst Agents

For market/financial analysis:

```python
config = {
    "agent_type": "analyst",
    "model": "openai:gpt-4o",  # Balanced model
    "temperature": 0.5,  # Neutral for analysis
    "max_tokens": 3000   # Detailed responses
}
```

## Error Handling

### Provider Errors

```python
try:
    response = self.invoke_llm(prompt)
except LLMProviderError as e:
    # Handle provider-specific errors
    if "rate limit" in str(e).lower():
        # Wait and retry
        time.sleep(60)
        response = self.invoke_llm(prompt)
    elif "authentication" in str(e).lower():
        # Switch to fallback provider
        self.switch_provider("openai")
        response = self.invoke_llm(prompt)
    else:
        raise
```

### Connection Testing

```python
# Test provider before use
if not self.test_connection():
    print(f"Warning: {self.provider_name} is not connected")
    # Try fallback
    self.switch_provider("openai")
```

## Performance Monitoring

### Track Usage

```python
# After LLM calls
metrics = self.get_performance_metrics()
print(f"Total calls: {metrics['call_count']}")
print(f"Total tokens: {metrics['total_tokens']}")
print(f"Total cost: ${metrics['total_cost']:.4f}")
```

### Cost Estimation

```python
# Estimate cost before call
provider = self.get_provider()
estimated_cost = provider.estimate_cost(
    model="gpt-4o-mini",
    prompt_tokens=1000,
    completion_tokens=500
)
print(f"Estimated cost: ${estimated_cost:.6f}")
```

## Testing Migration

### Unit Tests

```python
def test_agent_migration():
    # Test backward compatibility
    old_agent = OldAgent()
    new_agent = NewAgent()
    
    prompt = "Test prompt"
    
    old_response = old_agent.analyze(prompt)
    new_response = new_agent.analyze(prompt)
    
    # Responses should be similar
    assert len(new_response) > 0
    
    # Test provider switching
    new_agent.switch_provider("chutes")
    chutes_response = new_agent.analyze(prompt)
    assert len(chutes_response) > 0
```

### Integration Tests

```python
def test_full_workflow():
    # Test with different providers
    for provider in ["openai", "chutes"]:
        agent = BaseAgent({"provider": provider})
        
        # Test connection
        assert agent.test_connection()
        
        # Test invocation
        response = agent.invoke_llm("Test prompt")
        assert len(response) > 0
        
        # Check metrics
        metrics = agent.get_performance_metrics()
        assert metrics["call_count"] == 1
```

## Troubleshooting

### Common Issues

1. **Import Errors**: Ensure new modules are in Python path
2. **Configuration Errors**: Check environment variables and YAML config
3. **Provider Connection**: Test API keys and network connectivity
4. **Performance Issues**: Monitor token usage and costs

### Debug Mode

Enable debug logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Provider operations will be logged
agent = BaseAgent({"provider": "openai"})
```

### Fallback Strategy

Implement robust fallback:

```python
def robust_invoke(self, prompt, max_attempts=3):
    providers = ["chutes", "openai"]
    
    for attempt in range(max_attempts):
        for provider in providers:
            try:
                self.switch_provider(provider)
                return self.invoke_llm(prompt)
            except Exception as e:
                print(f"Provider {provider} failed: {e}")
                continue
    
    raise Exception("All providers failed")
```

## Best Practices

1. **Use Configuration**: Don't hardcode provider/model choices
2. **Handle Errors**: Implement proper error handling and fallbacks
3. **Monitor Performance**: Track usage and costs
4. **Test Thoroughly**: Test with all configured providers
5. **Document Changes**: Update agent documentation

## Migration Checklist

- [ ] Update imports to use BaseAgent
- [ ] Change class inheritance
- [ ] Replace direct OpenAI calls
- [ ] Update configuration handling
- [ ] Add error handling
- [ ] Implement performance monitoring
- [ ] Test with multiple providers
- [ ] Update documentation
- [ ] Deploy to staging environment
- [ ] Monitor performance in production

## Support

For migration assistance:
1. Review this guide thoroughly
2. Check example implementations in the codebase
3. Test migration in development environment
4. Monitor performance after deployment
5. Report issues to development team

This migration ensures your agents are ready for the multi-provider future while maintaining reliability and performance.