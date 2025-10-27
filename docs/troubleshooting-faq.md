# Troubleshooting FAQ - Provider System

## Overview

This comprehensive troubleshooting guide addresses common issues, errors, and solutions for the Trading Agents multi-provider LLM system. It covers configuration problems, API issues, performance concerns, and integration challenges.

## Table of Contents

1. [Configuration Issues](#configuration-issues)
2. [API Connection Problems](#api-connection-problems)
3. [Model Selection Issues](#model-selection-issues)
4. [Performance Problems](#performance-problems)
5. [Integration Errors](#integration-errors)
6. [Provider-Specific Issues](#provider-specific-issues)
7. [Debugging Tools](#debugging-tools)
8. [Common Error Messages](#common-error-messages)
9. [Performance Tuning](#performance-tuning)
10. [Emergency Procedures](#emergency-procedures)

## Configuration Issues

### Q: API key not found in configuration

**Error Message:**
```
LLMProviderConfigError: OPENAI_API_KEY not found in configuration
```

**Causes & Solutions:**

1. **Environment variable not set**
   ```bash
   # Check if variable is set
   echo $OPENAI_API_KEY
   
   # Set the variable
   export OPENAI_API_KEY="sk-your-api-key-here"
   
   # Or add to .env file
   echo "OPENAI_API_KEY=sk-your-api-key-here" >> .env
   ```

2. **.env file not being loaded**
   ```bash
   # Ensure .env is in project root
   ls -la .env
   
   # Load .env manually
   source .env
   
   # Install python-dotenv if missing
   pip install python-dotenv
   ```

3. **YAML configuration syntax error**
   ```yaml
   # Incorrect
   providers:
     openai:
       api_key: $OPENAI_API_KEY  # Missing braces
   
   # Correct
   providers:
     openai:
       api_key: ${OPENAI_API_KEY}  # Proper variable substitution
   ```

### Q: Configuration file not found

**Error Message:**
```
FileNotFoundError: Configuration file not found: config/llm_providers.yaml
```

**Solutions:**

1. **Create missing configuration directory**
   ```bash
   mkdir -p config
   ```

2. **Create basic configuration file**
   ```yaml
   # config/llm_providers.yaml
   providers:
     openai:
       api_key: ${OPENAI_API_KEY}
       timeout: 30
   
   default_provider: "openai"
   ```

3. **Check file permissions**
   ```bash
   # Ensure readable permissions
   chmod 644 config/llm_providers.yaml
   
   # Check ownership
   ls -la config/llm_providers.yaml
   ```

### Q: Invalid YAML syntax

**Error Message:**
```
yaml.scanner.ScannerError: while scanning for the next token
```

**Common Issues & Fixes:**

1. **Incorrect indentation**
   ```yaml
   # Wrong
   providers:
   openai:
     api_key: ${OPENAI_API_KEY}
   
   # Right
   providers:
     openai:
       api_key: ${OPENAI_API_KEY}
   ```

2. **Missing colons**
   ```yaml
   # Wrong
   providers
     openai
       api_key ${OPENAI_API_KEY}
   
   # Right
   providers:
     openai:
       api_key: ${OPENAI_API_KEY}
   ```

3. **Quote issues**
   ```yaml
   # Wrong
   api_key: $OPENAI_API_KEY
   timeout: 30s
   
   # Right
   api_key: ${OPENAI_API_KEY}
   timeout: 30
   ```

**YAML Validation Tools:**
```bash
# Install YAML linter
pip install yamllint

# Validate configuration
yamllint config/llm_providers.yaml

# Online validator
# https://yaml-online-parser.appspot.com/
```

## API Connection Problems

### Q: Connection timeout errors

**Error Message:**
```
LLMProviderAPIError: Request timeout after 30 seconds
```

**Solutions:**

1. **Increase timeout values**
   ```yaml
   providers:
     openai:
       timeout: 60  # Increase from 30
     chutes:
       timeout: 45  # Increase from 30
   ```

2. **Check network connectivity**
   ```bash
   # Test OpenAI connectivity
   curl -I https://api.openai.com/v1/models
   
   # Test Chutes.ai connectivity
   curl -I https://api.chutes.ai/v1/models
   
   # Check DNS resolution
   nslookup api.openai.com
   nslookup api.chutes.ai
   ```

3. **Verify firewall/proxy settings**
   ```bash
   # Check if ports are blocked
   telnet api.openai.com 443
   telnet api.chutes.ai 443
   
   # Set proxy if needed
   export HTTP_PROXY=http://proxy.company.com:8080
   export HTTPS_PROXY=http://proxy.company.com:8080
   ```

### Q: Authentication failures

**Error Message:**
```
LLMProviderAPIError: Authentication failed: Invalid API key
```

**Troubleshooting Steps:**

1. **Verify API key validity**
   ```bash
   # Test OpenAI key
   curl -H "Authorization: Bearer $OPENAI_API_KEY" \
        https://api.openai.com/v1/models
   
   # Test Chutes.ai key
   curl -H "Authorization: Bearer $CHUTES_API_KEY" \
        https://api.chutes.ai/v1/models
   ```

2. **Check for common key issues**
   ```python
   # Validate API key format
   import re
   
   def validate_openai_key(key):
       return key.startswith('sk-') and len(key) > 20
   
   def validate_chutes_key(key):
       return len(key) > 10 and not key.startswith('sk-')
   
   # Test your keys
   print("OpenAI key valid:", validate_openai_key("your-key"))
   print("Chutes key valid:", validate_chutes_key("your-key"))
   ```

3. **Regenerate API keys if needed**
   - OpenAI: Visit [OpenAI Platform](https://platform.openai.com/api-keys)
   - Chutes.ai: Visit [Chutes.ai Dashboard](https://chutes.ai/dashboard)

### Q: Rate limit errors

**Error Message:**
```
LLMProviderAPIError: Rate limit exceeded: Too many requests
```

**Solutions:**

1. **Implement exponential backoff**
   ```python
   import time
   import random
   
   def invoke_with_backoff(provider, model, prompt, max_retries=5):
       for attempt in range(max_retries):
           try:
               return provider.invoke(model, prompt)
           except LLMProviderAPIError as e:
               if "rate limit" in str(e).lower() and attempt < max_retries - 1:
                   # Exponential backoff with jitter
                   delay = (2 ** attempt) + random.uniform(0, 1)
                   print(f"Rate limited, waiting {delay:.2f}s...")
                   time.sleep(delay)
               else:
                   raise
   ```

2. **Configure rate limiting**
   ```yaml
   providers:
     openai:
       rate_limits:
         requests_per_minute: 100  # Reduce from default
         tokens_per_minute: 50000
     chutes:
       rate_limits:
         requests_per_minute: 50   # Conservative limit
         tokens_per_minute: 30000
   ```

3. **Use multiple providers for load balancing**
   ```yaml
   provider_selection:
     strategy: "balanced"
     weights:
       openai: 0.6
       chutes: 0.4
   ```

## Model Selection Issues

### Q: Model not found error

**Error Message:**
```
LLMProviderAPIError: Model 'invalid-model' not found
```

**Solutions:**

1. **List available models**
   ```bash
   # List all models
   python cli/main.py --list-models
   
   # List provider-specific models
   python cli/main.py --list-models --provider openai
   python cli/main.py --list-models --provider chutes
   ```

2. **Check model name spelling**
   ```python
   from tradingagents.providers.registry import ProviderRegistry
   
   registry = ProviderRegistry()
   provider = registry.get_provider("openai")
   models = provider.get_models()
   
   # Print all available models
   for model_type, model_list in models.items():
       print(f"{model_type}:")
       for model in model_list:
           print(f"  - {model.name}")
   ```

3. **Validate Chutes.ai UUID format**
   ```python
   import re
   
   def validate_uuid(uuid_string):
       pattern = r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
       return bool(re.match(pattern, uuid_string.lower()))
   
   # Test UUID
   uuid = "aa5ff190-f995-5edf-9331-ea8fc5734f3e"
   print(f"UUID valid: {validate_uuid(uuid)}")
   ```

### Q: Model type confusion

**Issue:** Using quick_think model for deep analysis tasks

**Solution:** Understand model types and use appropriately

```python
# Model type guidelines
MODEL_GUIDELINES = {
    "quick_think": {
        "use_cases": ["Simple queries", "Quick summaries", "Basic analysis"],
        "models": {
            "openai": ["gpt-3.5-turbo"],
            "chutes": ["aa5ff190-f995-5edf-9331-ea8fc5734f3e"]
        }
    },
    "deep_think": {
        "use_cases": ["Complex analysis", "Strategic thinking", "Detailed research"],
        "models": {
            "openai": ["gpt-4", "gpt-4-turbo"],
            "chutes": ["bb6ff291-g006-6feg-0442-fb9gd6845g4f"]
        }
    }
}

def select_model_for_task(task_complexity, provider="openai"):
    if task_complexity == "simple":
        model_type = "quick_think"
    else:
        model_type = "deep_think"
    
    return MODEL_GUIDELINES[model_type]["models"][provider][0]
```

## Performance Problems

### Q: Slow response times

**Symptoms:** Responses taking >10 seconds

**Diagnosis & Solutions:**

1. **Measure response times**
   ```python
   import time
   from tradingagents.providers.registry import ProviderRegistry
   
   def benchmark_provider(provider_name, model, prompt):
       registry = ProviderRegistry()
       provider = registry.get_provider(provider_name)
       
       start_time = time.time()
       response = provider.invoke(model, prompt)
       end_time = time.time()
       
       print(f"{provider_name} response time: {end_time - start_time:.2f}s")
       return response
   ```

2. **Optimize configuration**
   ```yaml
   # Enable caching
   caching:
     enabled: true
     ttl: 300  # 5 minutes
     max_size: 1000
   
   # Reduce timeouts
   providers:
     openai:
       timeout: 15  # Reduce from 30
     chutes:
       timeout: 15  # Reduce from 30
   ```

3. **Use faster models for simple tasks**
   ```python
   def choose_optimal_model(task_complexity, provider="openai"):
       if task_complexity == "simple":
           return "gpt-3.5-turbo" if provider == "openai" else "aa5ff190-f995-5edf-9331-ea8fc5734f3e"
       else:
           return "gpt-4" if provider == "openai" else "bb6ff291-g006-6feg-0442-fb9gd6845g4f"
   ```

### Q: High memory usage

**Symptoms:** Memory usage increasing over time

**Solutions:**

1. **Clear provider cache**
   ```python
   from tradingagents.providers.registry import ProviderRegistry
   
   registry = ProviderRegistry()
   registry.clear_cache()
   ```

2. **Configure cache limits**
   ```yaml
   caching:
     enabled: true
     max_size: 500  # Reduce from 1000
     strategy: "lru"  # Least Recently Used
   ```

3. **Monitor memory usage**
   ```python
   import psutil
   import os
   
   def monitor_memory():
       process = psutil.Process(os.getpid())
       memory_info = process.memory_info()
       
       return {
           "rss_mb": memory_info.rss / 1024 / 1024,
           "vms_mb": memory_info.vms / 1024 / 1024
       }
   
   # Usage
   memory = monitor_memory()
   print(f"Memory usage: {memory['rss_mb']:.1f} MB RSS")
   ```

## Integration Errors

### Q: Import errors

**Error Message:**
```
ImportError: No module named 'tradingagents.providers'
```

**Solutions:**

1. **Check Python path**
   ```python
   import sys
   print("Python path:")
   for path in sys.path:
       print(f"  - {path}")
   ```

2. **Install package in development mode**
   ```bash
   # Navigate to project root
   cd /path/to/trading-agents
   
   # Install in development mode
   pip install -e .
   
   # Verify installation
   python -c "from tradingagents.providers.registry import ProviderRegistry; print('Import successful')"
   ```

3. **Check module structure**
   ```bash
   # Verify __init__.py files exist
   find tradingagents -name "__init__.py"
   
   # Should show:
   # tradingagents/__init__.py
   # tradingagents/providers/__init__.py
   # tradingagents/providers/base.py
   # etc.
   ```

### Q: Web UI integration issues

**Symptoms:** Model dropdown not populating, provider selection not working

**Debugging Steps:**

1. **Check provider registry in Web UI**
   ```python
   # In webui/components/enhanced_config_panel.py
   from tradingagents.providers.registry import ProviderRegistry
   
   def debug_providers():
       try:
           registry = ProviderRegistry()
           providers = registry.list_providers()
           print(f"Available providers: {providers}")
           
           all_models = registry.get_all_models()
           print(f"All models: {all_models}")
       except Exception as e:
           print(f"Registry error: {e}")
           import traceback
           traceback.print_exc()
   ```

2. **Check callback registration**
   ```python
   # Verify callbacks are properly registered
   import dash
   from dash import callback, Input, Output
   
   @callback(
       Output('model-dropdown', 'options'),
       Input('provider-dropdown', 'value')
   )
   def update_models(provider_name):
       print(f"Callback triggered with provider: {provider_name}")
       # ... rest of function
   ```

3. **Test with simple example**
   ```python
   # Create minimal test case
   import dash
   from dash import dcc, html, Input, Output, callback
   from tradingagents.providers.registry import ProviderRegistry
   
   app = dash.Dash(__name__)
   
   app.layout = html.Div([
       dcc.Dropdown(id='provider-dropdown', options=[
           {'label': 'OpenAI', 'value': 'openai'},
           {'label': 'Chutes.ai', 'value': 'chutes'}
       ], value='openai'),
       html.Div(id='output')
   ])
   
   @callback(Output('output', 'children'), Input('provider-dropdown', 'value'))
   def test_provider(provider):
       try:
           registry = ProviderRegistry()
           provider_instance = registry.get_provider(provider)
           return f"Successfully loaded {provider} provider"
       except Exception as e:
           return f"Error loading {provider}: {e}"
   ```

## Provider-Specific Issues

### OpenAI Provider Issues

#### Q: OpenAI library version conflicts

**Error Message:**
```
AttributeError: module 'openai' has no attribute 'ChatCompletion'
```

**Solution:** Update to latest OpenAI library version

```bash
# Uninstall old version
pip uninstall openai

# Install latest version
pip install openai>=1.0.0

# Verify version
python -c "import openai; print(openai.__version__)"
```

#### Q: Embedding issues with OpenAI

**Error Message:**
```
LLMProviderAPIError: Embedding model not found
```

**Solutions:**

1. **Use correct embedding model**
   ```python
   # Correct embedding models
   EMBEDDING_MODELS = [
       "text-embedding-ada-002",
       "text-embedding-3-small",
       "text-embedding-3-large"
   ]
   ```

2. **Check embedding availability**
   ```python
   def test_embeddings():
       registry = ProviderRegistry()
       provider = registry.get_provider("openai")
       
       try:
           embedding = provider.get_embedding("test text")
           print(f"Embedding successful: {len(embedding)} dimensions")
       except Exception as e:
           print(f"Embedding failed: {e}")
   ```

### Chutes.ai Provider Issues

#### Q: UUID model validation failures

**Error Message:**
```
LLMProviderAPIError: Invalid model UUID format
```

**Solution:** Validate and correct UUID format

```python
import re
import uuid

def validate_and_fix_uuid(model_id):
    """Validate and fix UUID format"""
    
    # Check if it's already a valid UUID
    try:
        uuid.UUID(model_id)
        return model_id
    except ValueError:
        pass
    
    # Try to extract UUID from string
    uuid_pattern = r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}'
    match = re.search(uuid_pattern, model_id.lower())
    
    if match:
        return match.group()
    else:
        raise ValueError(f"No valid UUID found in: {model_id}")

# Usage
try:
    fixed_uuid = validate_and_fix_uuid("model-aa5ff190-f995-5edf-9331-ea8fc5734f3e-v2")
    print(f"Valid UUID: {fixed_uuid}")
except ValueError as e:
    print(f"UUID validation failed: {e}")
```

#### Q: Chutes.ai doesn't support embeddings

**Error Message:**
```
LLMProviderAPIError: Chutes.ai does not support embeddings
```

**Solution:** Use OpenAI for embeddings

```python
def get_embedding_with_fallback(text, preferred_provider="chutes"):
    """Get embedding with provider fallback"""
    
    registry = ProviderRegistry()
    
    try:
        provider = registry.get_provider(preferred_provider)
        if provider.supports_embeddings():
            return provider.get_embedding(text)
        else:
            print(f"{preferred_provider} doesn't support embeddings, using OpenAI")
            openai_provider = registry.get_provider("openai")
            return openai_provider.get_embedding(text)
    except Exception as e:
        print(f"Embedding generation failed: {e}")
        # Final fallback to OpenAI
        openai_provider = registry.get_provider("openai")
        return openai_provider.get_embedding(text)
```

## Debugging Tools

### 1. Provider Health Check

```python
from tradingagents.providers.registry import ProviderRegistry
import json

def comprehensive_health_check():
    """Comprehensive health check for all providers"""
    
    registry = ProviderRegistry()
    results = {}
    
    for provider_name in registry.list_providers():
        try:
            provider = registry.get_provider(provider_name)
            
            # Test connection
            connection_ok = provider.test_connection()
            
            # Get models
            models = provider.get_models()
            model_count = sum(len(m) for m in models.values())
            
            # Test embedding support
            supports_embeddings = provider.supports_embeddings()
            
            # Test basic invocation
            try:
                if provider_name == "openai":
                    test_model = "gpt-3.5-turbo"
                else:
                    test_model = "aa5ff190-f995-5edf-9331-ea8fc5734f3e"
                
                response = provider.invoke(test_model, "Health check")
                invocation_ok = True
                response_time = response.response_time
            except Exception as e:
                invocation_ok = False
                response_time = None
            
            results[provider_name] = {
                "connection": connection_ok,
                "model_count": model_count,
                "supports_embeddings": supports_embeddings,
                "invocation": invocation_ok,
                "response_time": response_time,
                "status": "healthy" if all([connection_ok, invocation_ok]) else "unhealthy"
            }
            
        except Exception as e:
            results[provider_name] = {
                "status": "error",
                "error": str(e)
            }
    
    return results

# Usage
health_results = comprehensive_health_check()
print(json.dumps(health_results, indent=2))
```

### 2. Configuration Validator

```python
import os
import yaml
from pathlib import Path

def validate_configuration():
    """Validate complete configuration setup"""
    
    issues = []
    warnings = []
    
    # Check environment variables
    required_env_vars = ["OPENAI_API_KEY", "CHUTES_API_KEY"]
    for var in required_env_vars:
        if not os.getenv(var):
            issues.append(f"Missing environment variable: {var}")
    
    # Check configuration file
    config_path = Path("config/llm_providers.yaml")
    if not config_path.exists():
        issues.append("Configuration file not found: config/llm_providers.yaml")
    else:
        try:
            with open(config_path) as f:
                config = yaml.safe_load(f)
            
            # Validate YAML structure
            if "providers" not in config:
                issues.append("Missing 'providers' section in configuration")
            
            if "default_provider" not in config:
                warnings.append("Missing 'default_provider' in configuration")
            
            # Validate provider configurations
            providers = config.get("providers", {})
            for provider_name, provider_config in providers.items():
                if "api_key" not in provider_config:
                    issues.append(f"Missing api_key for provider: {provider_name}")
                
                # Check if API key is properly referenced
                api_key = provider_config.get("api_key", "")
                if api_key.startswith("${") and api_key.endswith("}"):
                    env_var = api_key[2:-1]
                    if not os.getenv(env_var):
                        issues.append(f"Environment variable not set: {env_var}")
        
        except yaml.YAMLError as e:
            issues.append(f"YAML syntax error: {e}")
    
    return {
        "issues": issues,
        "warnings": warnings,
        "valid": len(issues) == 0
    }

# Usage
validation_result = validate_configuration()
if not validation_result["valid"]:
    print("Configuration validation failed:")
    for issue in validation_result["issues"]:
        print(f"  ❌ {issue}")
else:
    print("✅ Configuration is valid")

if validation_result["warnings"]:
    print("Warnings:")
    for warning in validation_result["warnings"]:
        print(f"  ⚠️  {warning}")
```

### 3. Performance Monitor

```python
import time
import statistics
from contextlib import contextmanager
from tradingagents.providers.registry import ProviderRegistry

class PerformanceMonitor:
    def __init__(self):
        self.metrics = {}
    
    @contextmanager
    def measure(self, provider_name, operation):
        """Context manager for measuring performance"""
        start_time = time.time()
        try:
            yield
            success = True
        except Exception as e:
            success = False
            error = str(e)
        finally:
            end_time = time.time()
            duration = end_time - start_time
            
            if provider_name not in self.metrics:
                self.metrics[provider_name] = {}
            
            if operation not in self.metrics[provider_name]:
                self.metrics[provider_name][operation] = []
            
            self.metrics[provider_name][operation].append({
                "duration": duration,
                "success": success,
                "timestamp": time.time()
            })
    
    def get_stats(self, provider_name, operation):
        """Get statistics for specific provider and operation"""
        if provider_name not in self.metrics:
            return None
        
        if operation not in self.metrics[provider_name]:
            return None
        
        data = self.metrics[provider_name][operation]
        durations = [d["duration"] for d in data if d["success"]]
        success_rate = sum(1 for d in data if d["success"]) / len(data)
        
        return {
            "count": len(data),
            "success_rate": success_rate,
            "avg_duration": statistics.mean(durations) if durations else 0,
            "min_duration": min(durations) if durations else 0,
            "max_duration": max(durations) if durations else 0,
            "median_duration": statistics.median(durations) if durations else 0
        }

# Usage
monitor = PerformanceMonitor()
registry = ProviderRegistry()

# Measure provider performance
for provider_name in ["openai", "chutes"]:
    provider = registry.get_provider(provider_name)
    
    with monitor.measure(provider_name, "invoke"):
        if provider_name == "openai":
            response = provider.invoke("gpt-3.5-turbo", "Performance test")
        else:
            response = provider.invoke("aa5ff190-f995-5edf-9331-ea8fc5734f3e", "Performance test")
    
    print(f"{provider_name}: {response.content[:50]}...")

# Get statistics
for provider_name in ["openai", "chutes"]:
    stats = monitor.get_stats(provider_name, "invoke")
    if stats:
        print(f"\n{provider_name} Performance:")
        print(f"  Success rate: {stats['success_rate']:.1%}")
        print(f"  Avg duration: {stats['avg_duration']:.2f}s")
        print(f"  Min/Max: {stats['min_duration']:.2f}s / {stats['max_duration']:.2f}s")
```

## Common Error Messages

### Configuration Errors

| Error | Cause | Solution |
|-------|--------|----------|
| `OPENAI_API_KEY not found` | Environment variable not set | Set environment variable or add to .env |
| `Invalid YAML syntax` | Configuration file syntax error | Fix YAML indentation and syntax |
| `Provider not registered` | Provider not in registry | Register provider before use |
| `Configuration validation failed` | Invalid config values | Check configuration schema |

### API Errors

| Error | Cause | Solution |
|-------|--------|----------|
| `Authentication failed` | Invalid API key | Verify and update API key |
| `Rate limit exceeded` | Too many requests | Implement backoff, reduce frequency |
| `Model not found` | Invalid model name | Check available models |
| `Request timeout` | Network or server issues | Increase timeout, check connectivity |
| `Insufficient quota` | API quota exceeded | Check billing, upgrade plan |

### Integration Errors

| Error | Cause | Solution |
|-------|--------|----------|
| `ImportError` | Module not found | Install package, check Python path |
| `AttributeError` | Wrong API version | Update libraries, check compatibility |
| `TypeError` | Parameter mismatch | Check function signatures |
| `ValueError` | Invalid parameter values | Validate input parameters |

## Performance Tuning

### 1. Caching Optimization

```yaml
# Optimal caching configuration
caching:
  enabled: true
  ttl: 300  # 5 minutes for balance
  max_size: 1000  # Reasonable memory limit
  strategy: "lru"  # Least Recently Used
  
  # Cache different content types appropriately
  cache_embeddings: true  # Embeddings rarely change
  cache_model_lists: true  # Model lists stable
  cache_responses: false   # Don't cache dynamic responses
```

### 2. Provider Selection Strategy

```yaml
# Cost-optimized configuration
provider_selection:
  strategy: "cost_optimized"
  weights:
    openai: 0.3  # Use less due to higher cost
    chutes: 0.7  # Use more due to lower cost
  
  failover:
    enabled: true
    threshold: 0.05  # Switch if 5% error rate
    cooldown: 300     # Wait 5 minutes before retry
```

### 3. Rate Limiting

```yaml
# Conservative rate limiting for stability
providers:
  openai:
    rate_limits:
      requests_per_minute: 100  # Conservative limit
      tokens_per_minute: 40000
      concurrent_requests: 3
    backoff_strategy: "exponential"
    max_backoff: 60
  
  chutes:
    rate_limits:
      requests_per_minute: 50   # Very conservative
      tokens_per_minute: 25000
      concurrent_requests: 2
    backoff_strategy: "linear"
    max_backoff: 30
```

## Emergency Procedures

### 1. Immediate Rollback

```bash
# Quick rollback to previous working state
git log --oneline -5  # Find last working commit
git revert HEAD --no-edit  # Revert current changes
git push origin main  # Push rollback
```

### 2. Provider Fallback

```python
def emergency_fallback(prompt):
    """Emergency fallback when all providers fail"""
    
    registry = ProviderRegistry()
    
    # Try each provider in order
    for provider_name in ["openai", "chutes"]:
        try:
            provider = registry.get_provider(provider_name)
            if provider.test_connection():
                if provider_name == "openai":
                    response = provider.invoke("gpt-3.5-turbo", prompt)
                else:
                    response = provider.invoke("aa5ff190-f995-5edf-9331-ea8fc5734f3e", prompt)
                return response
        except Exception as e:
            print(f"Provider {provider_name} failed: {e}")
            continue
    
    # All providers failed - return error message
    return "All LLM providers are currently unavailable. Please try again later."
```

### 3. Configuration Reset

```bash
# Reset to minimal working configuration
cat > config/llm_providers.yaml << 'EOF'
providers:
  openai:
    api_key: ${OPENAI_API_KEY}
    timeout: 30

default_provider: "openai"
fallback_provider: "openai"
EOF

# Reset environment variables
export DEFAULT_PROVIDER="openai"
export FALLBACK_PROVIDER="openai"
```

### 4. Service Restart

```bash
# Restart all services
systemctl restart trading-agents
systemctl restart trading-agents-webui
systemctl restart trading-agents-worker

# Or if using Docker
docker-compose down
docker-compose up -d

# Verify services are running
systemctl status trading-agents
docker-compose ps
```

## Getting Help

### 1. Enable Debug Logging

```python
import logging

# Enable comprehensive debug logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('debug.log'),
        logging.StreamHandler()
    ]
)

# Enable specific module logging
logger = logging.getLogger("tradingagents.providers")
logger.setLevel(logging.DEBUG)
```

### 2. Generate Diagnostic Report

```python
def generate_diagnostic_report():
    """Generate comprehensive diagnostic report"""
    
    import sys
    import os
    import platform
    import pkg_resources
    
    report = {
        "timestamp": time.time(),
        "system": {
            "platform": platform.platform(),
            "python_version": sys.version,
            "working_directory": os.getcwd()
        },
        "environment": {},
        "configuration": {},
        "providers": {},
        "errors": []
    }
    
    # Environment variables (sanitized)
    for key in ["OPENAI_API_KEY", "CHUTES_API_KEY", "DEFAULT_PROVIDER"]:
        value = os.getenv(key)
        if value:
            if "API_KEY" in key:
                report["environment"][key] = f"{value[:8]}...{value[-4:]}"
            else:
                report["environment"][key] = value
    
    # Package versions
    packages = ["openai", "httpx", "pyyaml", "dash"]
    for package in packages:
        try:
            version = pkg_resources.get_distribution(package).version
            report["system"][f"{package}_version"] = version
        except pkg_resources.DistributionNotFound:
            report["system"][f"{package}_version"] = "Not installed"
    
    # Provider health check
    try:
        registry = ProviderRegistry()
        report["providers"] = comprehensive_health_check()
    except Exception as e:
        report["errors"].append(f"Provider registry error: {e}")
    
    # Configuration validation
    try:
        config_validation = validate_configuration()
        report["configuration"] = config_validation
    except Exception as e:
        report["errors"].append(f"Configuration validation error: {e}")
    
    return report

# Generate and save report
report = generate_diagnostic_report()
with open("diagnostic_report.json", "w") as f:
    json.dump(report, f, indent=2)

print("Diagnostic report saved to diagnostic_report.json")
```

### 3. Contact Support

When contacting support, include:

1. **Diagnostic report** (from above)
2. **Error logs** (with debug logging enabled)
3. **Configuration files** (sanitized API keys)
4. **Steps to reproduce** the issue
5. **Expected vs actual behavior**

```bash
# Collect support information
python -c "
from diagnostic import generate_diagnostic_report
import json
report = generate_diagnostic_report()
print(json.dumps(report, indent=2))
" > support_info.json

# Collect recent logs
tail -100 logs/trading-agents.log > recent_logs.txt

# Create support package
tar -czf support_package_$(date +%Y%m%d_%H%M%S).tar.gz \
    support_info.json \
    recent_logs.txt \
    config/llm_providers.yaml \
    .env
```

## Conclusion

This troubleshooting guide covers the most common issues and solutions for the provider system. Key takeaways:

1. **Start with configuration validation** - Most issues stem from misconfiguration
2. **Use the debugging tools** - Health checks and monitors help identify problems
3. **Implement proper error handling** - Fallback mechanisms ensure reliability
4. **Monitor performance** - Proactive monitoring prevents issues
5. **Keep documentation handy** - Quick reference saves time

For additional support:
- Review the [Implementation Guide](provider-implementation-guide.md)
- Check the [User Configuration Guide](user-configuration-guide.md)
- Consult the [Migration Guide](migration-guide.md)
- Join community forums for peer support

Remember that most issues can be resolved by:
1. Validating configuration
2. Checking API keys and connectivity
3. Using appropriate models for tasks
4. Implementing proper error handling
5. Monitoring system performance